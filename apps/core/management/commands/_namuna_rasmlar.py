"""demo_data uchun portfolio rasmlari: Pillow bilan chiziladigan sodda "fotolar".

Bular faqat taqdimot va sinov uchun. Haqiqiy loyihada ustalar o'z ishlarining rasmini yuklaydi.
"""
import io
import random

from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFilter

OLCHAM = (1200, 900)


def _yoruglik(rasm, kuch=0.35):
    """Bir tomondan tushgan yorug'lik: tekis rang "rasm"ga o'xshab qolishi uchun."""
    # Chap-yuqoridan yorug', o'ng-pastga qarab sekin qorong'ilashadi (keskin chegarasiz)
    eni, boyi = rasm.size
    gorizontal = Image.linear_gradient('L').rotate(90).resize((eni, boyi))
    vertikal = Image.linear_gradient('L').resize((eni, boyi))
    niqob = Image.blend(gorizontal, vertikal, 0.5).point(lambda v: 255 - v)
    qora = Image.new('RGB', rasm.size, (20, 24, 30))
    return Image.blend(rasm, Image.composite(rasm, qora, niqob), kuch)


def _shovqin(rasm, kuch=10):
    shovqin = Image.effect_noise(rasm.size, kuch).convert('RGB')
    return Image.blend(rasm, shovqin, 0.06)


def _kafel(rang, chok=(235, 235, 232), qator=6, ustun=8, siljish=False):
    rasm = Image.new('RGB', OLCHAM, chok)
    d = ImageDraw.Draw(rasm)
    w, h = OLCHAM[0] / ustun, OLCHAM[1] / qator
    for r in range(qator + 1):
        boshi = (w / 2 if siljish and r % 2 else 0)
        for c in range(-1, ustun + 1):
            x, y = c * w + boshi, r * h
            ton = random.randint(-8, 8)
            d.rectangle([x + 4, y + 4, x + w - 4, y + h - 4], fill=tuple(max(0, min(255, k + ton)) for k in rang))
    return rasm


def _devor(rang):
    return Image.new('RGB', OLCHAM, rang)


def santexnik(variant):
    rasm = _kafel((214, 226, 233) if variant % 2 else (240, 240, 236), qator=5, ustun=6)
    d = ImageDraw.Draw(rasm)
    # Rakovina va kran
    d.rounded_rectangle([330, 470, 870, 640], 40, fill=(250, 250, 250), outline=(200, 205, 210), width=4)
    d.ellipse([430, 500, 770, 600], fill=(225, 230, 235))
    d.rounded_rectangle([585, 330, 615, 500], 12, fill=(170, 176, 184))
    d.rounded_rectangle([585, 330, 700, 360], 12, fill=(170, 176, 184))
    d.rounded_rectangle([560, 300, 640, 330], 10, fill=(150, 156, 165))
    # Quvurlar
    d.rectangle([590, 640, 610, 900], fill=(185, 190, 196))
    return rasm


def elektrik(variant):
    rasm = _devor((236, 232, 224) if variant % 2 else (226, 230, 236))
    d = ImageDraw.Draw(rasm)
    for i, x in enumerate((360, 640)):
        d.rounded_rectangle([x, 380, x + 200, 580], 24, fill=(252, 252, 250), outline=(205, 205, 200), width=3)
        d.ellipse([x + 45, 425, x + 155, 535], fill=(238, 238, 235), outline=(210, 210, 205), width=2)
        if i == 0:
            d.ellipse([x + 75, 470, x + 90, 485], fill=(60, 60, 60))
            d.ellipse([x + 110, 470, x + 125, 485], fill=(60, 60, 60))
        else:
            d.rounded_rectangle([x + 85, 440, x + 115, 520], 8, fill=(225, 225, 222), outline=(190, 190, 185))
    d.line([(0, 200), (1200, 200)], fill=(214, 210, 200), width=6)
    return rasm


def kafelchi(variant):
    ranglar = [(196, 182, 160), (120, 132, 140), (230, 226, 218), (90, 110, 128)]
    return _kafel(ranglar[variant % 4], chok=(208, 206, 200), qator=4 + variant % 3, ustun=5 + variant % 3,
                  siljish=variant % 2 == 0)


def konditsioner(variant):
    rasm = _devor((238, 236, 230) if variant % 2 else (224, 229, 235))
    d = ImageDraw.Draw(rasm)
    d.rounded_rectangle([220, 260, 980, 470], 36, fill=(250, 250, 250), outline=(214, 214, 214), width=3)
    for y in range(420, 455, 9):
        d.line([(300, y), (900, y)], fill=(215, 218, 222), width=3)
    d.ellipse([900, 300, 916, 316], fill=(70, 190, 120))
    d.rectangle([880, 470, 896, 900], fill=(236, 236, 236))
    return rasm


def mebelchi(variant):
    rasm = _devor((232, 228, 220))
    d = ImageDraw.Draw(rasm)
    yogoch = [(156, 112, 72), (196, 160, 118), (70, 78, 90)][variant % 3]
    d.rectangle([140, 160, 1060, 820], fill=yogoch)
    for x in (140, 450, 760):
        d.rectangle([x + 12, 172, x + 288, 808], outline=tuple(k - 25 for k in yogoch), width=5)
        d.rounded_rectangle([x + 250, 430, x + 262, 560], 6, fill=(210, 210, 214))
    for y in range(180, 820, 22):
        d.line([(150, y), (1050, y + random.randint(-4, 4))], fill=tuple(k - 10 for k in yogoch), width=1)
    return rasm


CHIZUVCHILAR = {
    'santexnik': santexnik,
    'elektrik': elektrik,
    'kafelchi': kafelchi,
    'konditsioner': konditsioner,
    'mebelchi': mebelchi,
}


def namuna_rasm(slug, variant):
    chiz = CHIZUVCHILAR.get(slug, kafelchi)
    rasm = chiz(variant)
    rasm = _yoruglik(_shovqin(rasm)).filter(ImageFilter.GaussianBlur(0.6))
    bufer = io.BytesIO()
    rasm.save(bufer, format='JPEG', quality=88)
    return ContentFile(bufer.getvalue(), name=f'{slug}_{variant}.jpg')
