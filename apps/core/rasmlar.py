"""Foydalanuvchi yuklagan rasmlarni xavfsiz saqlashga tayyorlash (portfolio va ariza rasmlari uchun umumiy)."""
import io

from django.conf import settings
from django.core.files.base import ContentFile
from PIL import Image, ImageOps, UnidentifiedImageError

from apps.core.exceptions import BiznesXatosi

# Ichki ishlov uchun eng katta o'lcham: undan kattasi ochilishi bilan kichraytiriladi (xotirani tejash)
ISHLOV_OLCHAMI = (3200, 3200)
KATTA_OLCHAM = (1600, 1600)  # to'liq ekranda ko'rish uchun yetarli, telefondan 4–8 MB keladigan rasm ~300 KB bo'ladi


def rasmni_och(fayl):
    """Faylni Pillow rasmi sifatida ochadi, burilishini to'g'rilaydi va RGB'ga o'tkazadi.

    - Telefon rasmni yon tomonga burib saqlaydi va burilishni EXIF'da yozadi: rasm to'g'rilanadi.
    - Shaffof fon (PNG) oq bilan to'ldiriladi, aks holda JPEG'da qora bo'lib qoladi.
    """
    try:
        fayl.seek(0)
        rasm = Image.open(fayl)  # bu hali piksellarni o'qimaydi, faqat sarlavhani
        # Piksellar xotiraga yuklanishidan OLDIN o'lcham tekshiriladi: 150 KB'lik bir rangli PNG ham
        # 12000x12000 bo'lishi va ochilganda 1 GB dan ko'p xotira egallab serverni to'xtatishi mumkin
        eni, boyi = rasm.size
        if eni * boyi > settings.RASM_MAX_PIKSEL:
            raise BiznesXatosi(
                f"Rasm o'lchami juda katta ({eni}×{boyi}). Kichikroq rasm yuklang.", code='rasm_katta',
            )
        # Ishlov berish o'lchami cheklanadi: keyingi barcha nusxalar (burish, RGB) kichik rasm bilan ishlaydi.
        # JPEG'da draft() rasmni darhol kichraytirib o'qiydi — 12–50 Mpx telefon rasmi ham kam xotira oladi.
        if rasm.format == 'JPEG':
            rasm.draft('RGB', ISHLOV_OLCHAMI)
        rasm.thumbnail(ISHLOV_OLCHAMI, Image.Resampling.LANCZOS)
        rasm = ImageOps.exif_transpose(rasm)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as xato:
        raise BiznesXatosi("Rasmni o'qib bo'lmadi. JPG, PNG yoki WEBP fayl yuklang.", code='rasm_xato') from xato

    if rasm.mode in ('RGBA', 'LA', 'P'):
        rasm = rasm.convert('RGBA')
        fon = Image.new('RGB', rasm.size, (255, 255, 255))
        fon.paste(rasm, mask=rasm.getchannel('A'))
        return fon
    return rasm.convert('RGB')


def jpeg(rasm, sifat=85):
    bufer = io.BytesIO()
    # exif= berilmaydi: GPS koordinatalar, telefon modeli va boshqa metama'lumotlar faylga yozilmaydi
    rasm.save(bufer, format='JPEG', quality=sifat, optimize=True, progressive=True)
    return ContentFile(bufer.getvalue(), name='rasm.jpg')


def katta_nusxa(rasm):
    katta = rasm.copy()
    katta.thumbnail(KATTA_OLCHAM, Image.Resampling.LANCZOS)
    return katta


def saqlashga_tayyorla(fayl):
    """Bitta yuklangan fayldan EXIF'siz, kichraytirilgan JPEG yasaydi.

    Asl fayl hech qachon saqlanmaydi: unda rasm olingan joyning GPS koordinatasi (mijozning uyi)
    bo'lishi mumkin, hajmi esa telefon rasmlarida 5–8 MB gacha yetadi.
    """
    return jpeg(katta_nusxa(rasmni_och(fayl)), 85)
