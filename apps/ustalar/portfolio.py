"""Usta portfoliosi: ishlarni yaratish, rasmlarni tayyorlash va tartiblash."""
import io

from django.conf import settings
from django.core.files.base import ContentFile
from django.db import transaction
from django.db.models import F, Max
from django.shortcuts import get_object_or_404
from PIL import Image, ImageOps, UnidentifiedImageError

from apps.core.exceptions import BiznesXatosi

from .models import Ish, IshRasm

KATTA_OLCHAM = (1600, 1600)  # to'liq ekranda ko'rish uchun yetarli, telefondan 4–8 MB keladigan rasm ~300 KB bo'ladi
KICHIK_OLCHAM = (640, 480)  # galereya va katalog kartochkasi (4:3, markazdan kesiladi)


def _jpeg(rasm, sifat):
    bufer = io.BytesIO()
    # exif= berilmaydi: GPS koordinatalar, telefon modeli va boshqa metama'lumotlar faylga yozilmaydi
    rasm.save(bufer, format='JPEG', quality=sifat, optimize=True, progressive=True)
    return ContentFile(bufer.getvalue(), name='rasm.jpg')


def rasmni_tayyorla(fayl):
    """Yuklangan rasmdan ikki JPEG yasaydi: katta (to'liq ko'rish) va kichik (galereya).

    - Telefon rasmni yon tomonga burib saqlaydi va burilishni EXIF'da yozadi: rasm to'g'rilanadi.
    - EXIF (shu jumladan rasm olingan joyning GPS koordinatasi) butunlay olib tashlanadi:
      ish mijozning uyida bajarilgan bo'ladi, uning manzili rasm orqali ochilib qolmasligi kerak.
    """
    try:
        fayl.seek(0)
        rasm = Image.open(fayl)
        rasm = ImageOps.exif_transpose(rasm)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as xato:
        raise BiznesXatosi("Rasmni o'qib bo'lmadi. JPG, PNG yoki WEBP fayl yuklang.", code='rasm_xato') from xato

    if rasm.mode in ('RGBA', 'LA', 'P'):
        # Shaffof fon (PNG) oq bilan to'ldiriladi, aks holda JPEG'da qora bo'lib qoladi
        rasm = rasm.convert('RGBA')
        fon = Image.new('RGB', rasm.size, (255, 255, 255))
        fon.paste(rasm, mask=rasm.getchannel('A'))
        rasm = fon
    else:
        rasm = rasm.convert('RGB')

    katta = rasm.copy()
    katta.thumbnail(KATTA_OLCHAM, Image.Resampling.LANCZOS)
    kichik = ImageOps.fit(rasm, KICHIK_OLCHAM, Image.Resampling.LANCZOS)
    return _jpeg(katta, 85), _jpeg(kichik, 80)


def _rasmlarni_saqla(ish, fayllar):
    boshi = (ish.rasmlar.aggregate(m=Max('tartib'))['m'] or 0) + 1 if ish.pk and ish.rasmlar.exists() else 0
    # Avval hammasi tekshiriladi: bittasi buzuq bo'lsa, qolganlari ham saqlanmaydi
    tayyor = [rasmni_tayyorla(f) for f in fayllar]
    for i, (katta, kichik) in enumerate(tayyor):
        IshRasm.objects.create(ish=ish, rasm=katta, kichik=kichik, tartib=boshi + i)


@transaction.atomic
def ish_yaratish(usta, *, rasmlar, **malumot):
    if usta.ishlar.count() >= settings.PORTFOLIO_ISH_SONI:
        raise BiznesXatosi(
            f"Portfolioda ko'pi bilan {settings.PORTFOLIO_ISH_SONI} ta ish bo'lishi mumkin. "
            "Eskiroq ishlardan birini o'chiring.",
            code='ish_chegarasi',
        )
    # Yangi ish ro'yxat boshiga chiqadi: usta odatda eng so'nggi ishini ko'rsatmoqchi bo'ladi
    usta.ishlar.update(tartib=F('tartib') + 1)
    ish = Ish.objects.create(usta=usta, tartib=0, **malumot)
    _rasmlarni_saqla(ish, rasmlar)
    return ish


@transaction.atomic
def rasm_qoshish(ish, fayllar):
    ish = Ish.objects.select_for_update().get(pk=ish.pk)
    joy = settings.PORTFOLIO_RASM_SONI - ish.rasmlar.count()
    if len(fayllar) > joy:
        raise BiznesXatosi(
            f"Bitta ishda ko'pi bilan {settings.PORTFOLIO_RASM_SONI} ta rasm bo'lishi mumkin "
            f"(yana {max(joy, 0)} ta qo'shish mumkin).",
            code='rasm_chegarasi',
        )
    _rasmlarni_saqla(ish, fayllar)
    return ish


@transaction.atomic
def rasm_ochirish(ish, rasm_id):
    ish = Ish.objects.select_for_update().get(pk=ish.pk)
    rasm = get_object_or_404(ish.rasmlar, pk=rasm_id)
    if ish.rasmlar.count() <= 1:
        raise BiznesXatosi("Ishda kamida bitta rasm qolishi kerak.", code='oxirgi_rasm')
    rasm.delete()
    return ish


@transaction.atomic
def tartiblash(usta, idlar):
    """Usta ishlarining yangi tartibi: idlar ro'yxatidagi ketma-ketlik bo'yicha."""
    ishlar = {ish.pk: ish for ish in usta.ishlar.select_for_update()}
    if set(idlar) != set(ishlar) or len(idlar) != len(ishlar):
        raise BiznesXatosi("Ro'yxatda ustaning barcha ishlari bir martadan bo'lishi kerak.", code='tartib_xato')
    for tartib, pk in enumerate(idlar):
        ishlar[pk].tartib = tartib
    Ish.objects.bulk_update(ishlar.values(), ['tartib'])
