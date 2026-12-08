"""AI yordamchi: Telegram'dagi oddiy matnli xabarlarga Claude orqali javob beradi.

Oqim: mijoz xabari → tarix (bazadan oxirgi xabarlar) → Claude (asboblar bilan) → javob → tarixga yoziladi.

- ANTHROPIC_API_KEY berilmasa yordamchi o'chiq: bot avvalgidek ishlayveradi.
- Claude 5–15 soniya javob beradi, webhook esa Telegram'ga darhol 200 qaytarishi kerak.
  Shuning uchun javob fonda tayyorlanadi: Celery vazifasi (apps/yordamchi/tasks.py) yoki alohida oqim.
- Har chat uchun soatlik chegara bor: API pulli, bitta odam butun limitni sarflab qo'ymasin.
"""
import html
import json
import logging
from datetime import timedelta
from functools import lru_cache

from django.conf import settings
from django.db import close_old_connections
from django.utils import timezone

from apps.core.fon import fonda_bajar

from .asboblar import ASBOBLAR, bajar
from .models import SuhbatXabari
from .prompt import admin_murojaati, system_prompt

logger = logging.getLogger(__name__)

# Claude asbob chaqirib, natijani olib, yana chaqirishi mumkin. Cheksiz aylanib qolmasin.
ASBOB_QADAMLARI_CHEGARASI = 4


class YordamchiXatosi(Exception):
    """Claude javob bera olmadi (tarmoq, limit, kalit xato va h.k.)."""


def ai_yoqilgan():
    return bool(settings.ANTHROPIC_API_KEY)


@lru_cache(maxsize=1)
def _mijoz(kalit):
    # Import shu yerda: kalit berilmagan muhitda (testlar, lokal) kutubxona umuman yuklanmaydi
    import anthropic

    return anthropic.Anthropic(api_key=kalit, timeout=settings.AI_TIMEOUT, max_retries=1)


def mijoz():
    return _mijoz(settings.ANTHROPIC_API_KEY)


def tarixni_tozala(chat_id):
    SuhbatXabari.objects.filter(chat_id=chat_id).delete()


def limitdan_oshdimi(chat_id):
    bir_soat_oldin = timezone.now() - timedelta(hours=1)
    soni = SuhbatXabari.objects.filter(
        chat_id=chat_id, rol=SuhbatXabari.Rol.MIJOZ, yaratilgan__gte=bir_soat_oldin,
    ).count()
    return soni >= settings.AI_SOATLIK_CHEGARA


def _tarix(chat_id):
    """Oxirgi xabarlar Claude formatida. Ro'yxat mijoz xabari bilan boshlanishi shart."""
    oxirgilar = list(
        SuhbatXabari.objects.filter(chat_id=chat_id).order_by('-yaratilgan', '-pk')[:settings.AI_TARIX_UZUNLIGI]
    )
    oxirgilar.reverse()
    while oxirgilar and oxirgilar[0].rol != SuhbatXabari.Rol.MIJOZ:
        oxirgilar.pop(0)
    return [{'role': x.rol, 'content': x.matn} for x in oxirgilar]


def _eski_tarixni_ochir(chat_id):
    qoladiganlar = (
        SuhbatXabari.objects.filter(chat_id=chat_id)
        .order_by('-yaratilgan', '-pk')
        .values_list('pk', flat=True)[:settings.AI_TARIX_UZUNLIGI]
    )
    SuhbatXabari.objects.filter(chat_id=chat_id).exclude(pk__in=list(qoladiganlar)).delete()


def _claude_bilan_suhbat(xabarlar):
    """Claude'ni asboblar bilan chaqiradi va yakuniy matnli javobni qaytaradi."""
    import anthropic

    for _ in range(ASBOB_QADAMLARI_CHEGARASI):
        try:
            javob = mijoz().messages.create(
                model=settings.AI_MODEL,
                max_tokens=settings.AI_MAX_TOKENS,
                system=system_prompt(),
                tools=ASBOBLAR,
                messages=xabarlar,
            )
        except anthropic.APIError as xato:
            raise YordamchiXatosi(type(xato).__name__) from xato

        if javob.stop_reason != 'tool_use':
            matn = ''.join(blok.text for blok in javob.content if blok.type == 'text').strip()
            if not matn:
                raise YordamchiXatosi("Bo'sh javob")
            return matn

        xabarlar.append({'role': 'assistant', 'content': javob.content})
        natijalar = []
        for blok in javob.content:
            if blok.type != 'tool_use':
                continue
            natija = bajar(blok.name, blok.input or {})
            natijalar.append({
                'type': 'tool_result',
                'tool_use_id': blok.id,
                'content': json.dumps(natija, ensure_ascii=False, default=str),
            })
        xabarlar.append({'role': 'user', 'content': natijalar})

    raise YordamchiXatosi('Asbob qadamlari chegarasidan oshdi')


def javob_ber(chat_id, matn):
    """Mijoz xabariga yakuniy javob matnini qaytaradi (oddiy matn, HTML emas). Xato bo'lsa ham javob qaytadi."""
    matn = (matn or '').strip()
    if not matn:
        return "Savolingizni matn bilan yozing."
    if len(matn) > settings.AI_XABAR_UZUNLIGI:
        return f"Xabar juda uzun. Iltimos, {settings.AI_XABAR_UZUNLIGI} belgidan qisqaroq yozing."
    if limitdan_oshdimi(chat_id):
        return "Juda ko'p savol berildi. Bir soatdan keyin qaytadan yozing yoki saytdan foydalaning."

    xabarlar = _tarix(chat_id) + [{'role': 'user', 'content': matn}]
    try:
        javob = _claude_bilan_suhbat(xabarlar)
    except YordamchiXatosi as xato:
        logger.warning('AI yordamchi javob bera olmadi: %s', xato)
        return f"Kechirasiz, hozir javob bera olmayapman. Birozdan keyin urinib ko'ring yoki {admin_murojaati()}."
    except Exception:  # noqa: BLE001 — bot hech qachon jim qolmasligi kerak
        logger.exception('AI yordamchida kutilmagan xato')
        return f"Kechirasiz, xatolik yuz berdi. {admin_murojaati().capitalize()}."

    SuhbatXabari.objects.bulk_create([
        SuhbatXabari(chat_id=chat_id, rol=SuhbatXabari.Rol.MIJOZ, matn=matn),
        SuhbatXabari(chat_id=chat_id, rol=SuhbatXabari.Rol.YORDAMCHI, matn=javob),
    ])
    _eski_tarixni_ochir(chat_id)
    return javob


def _javob_tayyorla_va_yubor(chat_id, matn):
    from apps.accounts.telegram import bot_api, xabar_yubor

    try:
        bot_api('sendChatAction', chat_id=chat_id, action='typing')
        javob = javob_ber(chat_id, matn)
        # xabar_yubor HTML rejimida ishlaydi: AI matnidagi <, & belgilari teg bo'lib qolmasin
        xabar_yubor(chat_id, html.escape(javob, quote=False))
    finally:
        if settings.BILDIRISHNOMA_FONDA:
            close_old_connections()


def javob_yubor(chat_id, matn):
    """Webhook'dan chaqiriladi: javobni fonda tayyorlab, Telegram'ga yuboradi.

    Celery yoqilgan bo'lsa — alohida "ai" navbatida (sekin Claude javoblari bildirishnomalarni ushlab qolmaydi,
    deploy paytida ham yo'qolmaydi), aks holda — alohida oqimda.
    """
    if settings.BILDIRISHNOMA_FONDA:
        from .tasks import ai_javob

        fonda_bajar(ai_javob, (chat_id, matn), zaxira=_javob_tayyorla_va_yubor)
    else:
        _javob_tayyorla_va_yubor(chat_id, matn)
