"""Ishni fonda bajarish: Celery bo'lsa — navbat orqali, bo'lmasa — alohida oqimda (thread).

Celery'siz muhitda (lokal ishlab chiqish, Render bepul tarifi) va Redis vaqtincha ishlamay qolganda ham
ish yo'qolmaydi: zaxira funksiya oqimda bajariladi. Sayt Telegram yoki Claude javobini kutib qolmaydi.
"""
import logging
import threading

from django.conf import settings

logger = logging.getLogger(__name__)

# Broker (Redis) javob bermasa, sayt uzoq kutib qolmasin: 2 marta qisqa urinib, keyin oqimga o'tamiz
NAVBAT_URINISHLARI = {'max_retries': 2, 'interval_start': 0.2}


def fonda_bajar(vazifa, args, zaxira):
    """vazifa — Celery vazifasi, zaxira — Celery ishlamasa oqimda chaqiriladigan oddiy funksiya (o'sha args bilan)."""
    if settings.CELERY_YOQILGAN:
        try:
            vazifa.apply_async(args=args, retry=True, retry_policy=NAVBAT_URINISHLARI)
            return
        except Exception:
            logger.exception("%s Celery navbatiga qo'yilmadi, oqimda bajariladi", vazifa.name)
    threading.Thread(target=zaxira, args=args, daemon=True).start()
