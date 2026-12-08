"""Hisoblar bo'yicha rejali vazifalar (Celery Beat jadvali: config/settings/base.py → CELERY_BEAT_SCHEDULE)."""
import logging

from celery import shared_task
from django.conf import settings
from django.core.management import call_command
from django.utils import timezone

from .models import TelefonTasdiq

logger = logging.getLogger(__name__)


@shared_task
def eski_tasdiq_kodlarini_tozala():
    """Muddati o'tgan Telegram tasdiqlash kodlarini o'chiradi.

    Kod 10 daqiqa amal qiladi, lekin yozuvlar bazada abadiy qolib, jadval to'xtovsiz o'sib borardi.
    Har kuni TASDIQ_KOD_SAQLASH (1 kun) dan eski yozuvlar o'chiriladi. Qaytaradi: o'chirilganlar soni.
    """
    chegara = timezone.now() - settings.TASDIQ_KOD_SAQLASH
    soni, _ = TelefonTasdiq.objects.filter(yaratilgan__lt=chegara).delete()
    logger.info("Eski tasdiqlash kodlari o'chirildi: %s ta", soni)
    return soni


@shared_task
def eskirgan_tokenlarni_tozala():
    """Muddati o'tgan JWT refresh tokenlarni bazadan o'chiradi.

    ROTATE_REFRESH_TOKENS va BLACKLIST_AFTER_ROTATION yoqilgan: har yangilanishda eski token qora ro'yxatga
    yoziladi. Muddati o'tgan tokenlar baribir ishlamaydi, ularni saqlash shart emas (SimpleJWT buyrug'i).
    """
    call_command('flushexpiredtokens')
