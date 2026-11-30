"""Ariza holati o'zgarganda mijoz va ustaga Telegram orqali xabar yuborish.

Qoidalar:
- Xabar faqat Telegram ulangan (bot raqamini tasdiqlagan) va bildirishnomalarni o'chirmagan odamga ketadi.
- Xabar tranzaksiya muvaffaqiyatli tugagandan keyin yuboriladi (on_commit): bazaga yozilmagan
  o'zgarish haqida xabar ketib qolmaydi.
- Telegram sekin yoki ishlamay qolsa ham sayt kutmaydi: xabar alohida oqimda yuboriladi.
- Foydalanuvchi botni bloklagan bo'lsa, chat_id o'chiriladi: keyin saytda "Telegram ulanmagan" ko'rinadi.
"""
import html
import logging
import threading

from django.conf import settings
from django.db import transaction

from apps.accounts.models import User
from apps.accounts.telegram import xabar_yubor

from .models import Ariza

logger = logging.getLogger(__name__)


def _som(qiymat):
    return f"{int(qiymat):,} so'm".replace(',', ' ')


def _ariza_tugmasi(user=None, ariza=None):
    """Arizani ochadigan tugma. Telegram faqat https havolani qabul qiladi.

    Ustaga — kabinetdagi aynan shu ariza varag'i, mijozga — "Arizalarim" sahifasi.
    """
    manzil = settings.FRONTEND_URL.rstrip('/')
    if not manzil.startswith('https://'):
        return None
    if ariza is not None and user is not None and user.pk == ariza.usta.user_id:
        yol = f'/kabinet/arizalar?ariza={ariza.pk}'
    else:
        yol = '/arizalarim'
    return {'inline_keyboard': [[{'text': 'Arizani ochish', 'url': f'{manzil}{yol}'}]]}


def _yubor_va_tekshir(user_id, chat_id, matn, klaviatura):
    javob = xabar_yubor(chat_id, matn, klaviatura)
    # 403: foydalanuvchi botni bloklagan yoki o'chirib yuborgan. Keyingi safar urinib o'tirmaymiz.
    if javob and not javob.get('ok') and javob.get('error_code') == 403:
        User.objects.filter(pk=user_id, telegram_chat_id=chat_id).update(telegram_chat_id=None)
        logger.info("Foydalanuvchi %s botni bloklagan: Telegram uzildi", user_id)


def yubor(user, matn, ariza=None):
    """Bitta foydalanuvchiga xabar. Telegram ulanmagan yoki o'chirilgan bo'lsa, hech narsa qilinmaydi."""
    if not settings.TELEGRAM_BOT_TOKEN:
        return
    if not user.telegram_chat_id or not user.bildirishnomalar:
        # Render loglarida "nega xabar bormadi?" degan savolga javob shu qatorda bo'ladi
        sabab = 'Telegram ulanmagan' if not user.telegram_chat_id else "bildirishnomalarni o'chirgan"
        logger.info("Bildirishnoma yuborilmadi: foydalanuvchi %s — %s", user.pk, sabab)
        return
    argumentlar = (user.pk, user.telegram_chat_id, matn, _ariza_tugmasi(user, ariza))

    def ishga_tushir():
        if settings.BILDIRISHNOMA_FONDA:
            threading.Thread(target=_yubor_va_tekshir, args=argumentlar, daemon=True).start()
        else:
            _yubor_va_tekshir(*argumentlar)

    transaction.on_commit(ishga_tushir)


def _sarlavha(ariza):
    """Har bir xabar boshida: qaysi ariza ekanini darhol tanib olish uchun."""
    return f"<b>{html.escape(ariza.kategoriya.nomi)}</b>: {html.escape(ariza.tavsif[:80])}"


def _ism(user):
    return html.escape(user.first_name or user.telefon)


# --- Hodisalar. Har biri services.py dagi bitta amaldan keyin chaqiriladi ---

def yangi_ariza(ariza):
    rasm = f"\n{ariza.rasmlar.count()} ta rasm biriktirilgan." if ariza.rasmlar.exists() else ''
    yubor(ariza.usta.user, ariza=ariza, matn=(
        f"🆕 <b>Yangi ariza</b> — {_ism(ariza.mijoz)}\n\n{_sarlavha(ariza)}\n"
        f"Manzil: {html.escape(ariza.manzil)}{rasm}\n\n"
        "Ishni ko'rib, narx taklif qiling."
    ))


def narx_taklif(ariza):
    izoh = f"\n<i>{html.escape(ariza.taklif_izoh)}</i>" if ariza.taklif_izoh else ''
    yubor(ariza.mijoz, ariza=ariza, matn=(
        f"💬 <b>{_ism(ariza.usta.user)} narx aytdi: {_som(ariza.taklif_narx)}</b>{izoh}\n\n{_sarlavha(ariza)}\n\n"
        "Rozi bo'lsangiz, saytda tasdiqlang: shundan keyin usta ishni boshlaydi."
    ))


def narx_qabul(ariza):
    yubor(ariza.usta.user, ariza=ariza, matn=(
        f"✅ <b>{_ism(ariza.mijoz)} narxga rozi bo'ldi: {_som(ariza.kelishilgan_narx)}</b>\n\n{_sarlavha(ariza)}\n"
        f"Manzil: {html.escape(ariza.manzil)}\n\nIshni bajargach, saytda \"Bajarildi\" deb belgilang."
    ))


def narx_rad(ariza, sabab=''):
    sabab_qatori = f"\nSabab: <i>{html.escape(sabab)}</i>" if sabab else ''
    yubor(ariza.usta.user, ariza=ariza, matn=(
        f"↩️ <b>{_ism(ariza.mijoz)} narxga rozi bo'lmadi</b>{sabab_qatori}\n\n{_sarlavha(ariza)}\n\n"
        "Boshqa narx taklif qilishingiz mumkin."
    ))


def bajarildi(ariza):
    yubor(ariza.mijoz, ariza=ariza, matn=(
        f"🏁 <b>{_ism(ariza.usta.user)} ishni bajarilgan deb belgiladi</b>\n\n{_sarlavha(ariza)}\n"
        f"Kelishilgan narx: {_som(ariza.kelishilgan_narx)}\n\n"
        "Ustaga baho qo'ying: bu boshqa mijozlarga usta tanlashda yordam beradi."
    ))


def bekor(ariza, kim):
    """Bekor qilgan odamga emas, ikkinchi tomonga yuboriladi."""
    if kim is not None and kim.pk == ariza.mijoz_id:
        qabul_qiluvchi, kim_matni = ariza.usta.user, f"Mijoz {_ism(ariza.mijoz)}"
    else:
        qabul_qiluvchi, kim_matni = ariza.mijoz, f"Usta {_ism(ariza.usta.user)}"
    yubor(qabul_qiluvchi, ariza=ariza, matn=f"❌ <b>{kim_matni} arizani bekor qildi</b>\n\n{_sarlavha(ariza)}")


def yangi_sharh(sharh):
    ariza = sharh.ariza
    matn = f"\n<i>{html.escape(sharh.matn[:300])}</i>" if sharh.matn else ''
    yubor(ariza.usta.user, ariza=ariza, matn=(
        f"⭐ <b>{_ism(ariza.mijoz)} sizga {sharh.baho} baho qo'ydi</b>{matn}\n\n{_sarlavha(ariza)}\n\n"
        "Sharhga saytda ochiq javob yozishingiz mumkin."
    ))


def holat_ozgardi(ariza, eski_status, *, kim=None, sabab=''):
    """services._status_ozgartir'dan keyin: yangi holatga qarab kerakli xabarni tanlaydi."""
    yangi = ariza.status
    if yangi == Ariza.Status.NARX_TAKLIF:
        narx_taklif(ariza)
    elif yangi == Ariza.Status.QABUL:
        narx_qabul(ariza)
    elif yangi == Ariza.Status.YANGI and eski_status == Ariza.Status.NARX_TAKLIF:
        narx_rad(ariza, sabab)
    elif yangi == Ariza.Status.BAJARILDI:
        bajarildi(ariza)
    elif yangi == Ariza.Status.BEKOR:
        bekor(ariza, kim)
