"""Demo ma'lumotlarni tanib olish.

`demo_data` buyrug'i (faqat DEBUG=True) foydalanuvchilarni shu prefiksli telefonlar bilan yaratadi.
Interfeys demo raqamlarni haqiqiydek ko'rsatmasligi uchun API `demo: true` belgisini qaytaradi.
Production'da (DEBUG=False) belgi hech qachon yoqilmaydi.
"""
from django.conf import settings

USTA_TELEFON_PREFIKSI = '+99890000'
MIJOZ_TELEFON_PREFIKSI = '+99891000'


def demo_foydalanuvchimi(user):
    return bool(settings.DEBUG and user and user.telefon.startswith(USTA_TELEFON_PREFIKSI))
