"""Usta portfoliosi: ishlarni yaratish, rasmlarni tayyorlash va tartiblash."""
from django.conf import settings
from django.db import transaction
from django.db.models import F, Max
from django.shortcuts import get_object_or_404
from PIL import Image, ImageOps

from apps.core.exceptions import BiznesXatosi
from apps.core.rasmlar import jpeg, katta_nusxa, rasmni_och

from .models import Ish, IshRasm

KICHIK_OLCHAM = (640, 480)  # galereya va katalog kartochkasi (4:3, markazdan kesiladi)


def rasmni_tayyorla(fayl):
    """Yuklangan rasmdan ikki JPEG yasaydi: katta (to'liq ko'rish) va kichik (galereya).

    Burilish to'g'rilanadi, EXIF (shu jumladan GPS) olib tashlanadi — apps/core/rasmlar.py ga qarang.
    Ish mijozning uyida bajarilgan bo'ladi, uning manzili rasm orqali ochilib qolmasligi kerak.
    """
    rasm = rasmni_och(fayl)
    kichik = ImageOps.fit(rasm, KICHIK_OLCHAM, Image.Resampling.LANCZOS)
    return jpeg(katta_nusxa(rasm), 85), jpeg(kichik, 80)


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
