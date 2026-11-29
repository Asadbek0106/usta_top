from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models

from .managers import UserManager

telefon_validator = RegexValidator(
    regex=r'^\+998\d{9}$',
    message="Telefon +998XXXXXXXXX formatida bo'lishi kerak",
)


class User(AbstractUser):
    username = None
    telefon = models.CharField(
        "Telefon raqam",
        max_length=13,
        unique=True,
        validators=[telefon_validator],
    )

    # Telegram bildirishnomalari. chat_id bot foydalanuvchining o'z raqamini (kontakt) olganda yoziladi:
    # Telegram raqamni o'zi tasdiqlagan bo'ladi, shuning uchun begona odam xabarlarni o'ziga ulab ololmaydi.
    telegram_chat_id = models.BigIntegerField("Telegram chat ID", null=True, blank=True, editable=False)
    bildirishnomalar = models.BooleanField(
        "Telegram bildirishnomalari", default=True,
        help_text="O'chirilsa, ariza holati o'zgarganda Telegram'ga xabar yuborilmaydi.",
    )

    USERNAME_FIELD = 'telefon'
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return self.get_full_name() or self.telefon


class TelefonTasdiq(models.Model):
    """Telegram bot bergan bir martalik kod: foydalanuvchi raqam haqiqatan uniki ekanini shu bilan isbotlaydi.

    Bot foydalanuvchidan Telegram kontaktini oladi (Telegram raqamni o'zi tasdiqlagan bo'ladi),
    shu raqam uchun kod yaratadi. Saytda ro'yxatdan o'tishda (yoki parolni tiklashda) kod tekshiriladi.
    """

    class Maqsad(models.TextChoices):
        ROYXAT = 'royxat', "Ro'yxatdan o'tish"
        TIKLASH = 'tiklash', "Parolni tiklash"

    telefon = models.CharField("Telefon raqam", max_length=13, db_index=True)
    maqsad = models.CharField("Maqsad", max_length=10, choices=Maqsad.choices, default=Maqsad.ROYXAT)
    kod = models.CharField("Kod", max_length=6)
    chat_id = models.BigIntegerField("Telegram chat ID")
    urinishlar = models.PositiveSmallIntegerField("Noto'g'ri urinishlar", default=0)
    ishlatilgan = models.BooleanField("Ishlatilgan", default=False)
    yaratilgan = models.DateTimeField("Yaratilgan", auto_now_add=True)

    class Meta:
        verbose_name = "Telefon tasdiqlash kodi"
        verbose_name_plural = "Telefon tasdiqlash kodlari"
        ordering = ('-yaratilgan',)

    def __str__(self):
        return f'{self.telefon} ({self.yaratilgan:%d.%m %H:%M})'
