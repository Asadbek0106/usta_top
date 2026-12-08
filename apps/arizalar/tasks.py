"""Arizalar bo'yicha Celery vazifalari."""
import logging

from celery import shared_task

from . import bildirishnomalar

logger = logging.getLogger(__name__)


class TelegramVaqtinchalikXato(Exception):
    """Telegram'ga xabar yetmadi, lekin keyinroq yetishi mumkin (tarmoq, 429 limit, 5xx)."""


@shared_task(
    autoretry_for=(TelegramVaqtinchalikXato,),
    retry_backoff=5,         # 5, 10, 20, 40 ... soniya kutib qayta urinadi
    retry_backoff_max=600,   # oraliq 10 daqiqadan oshmaydi
    retry_jitter=True,       # ko'p xabar bir vaqtda qayta yuborilib, Telegram limitiga yana urilmasin
    max_retries=6,
)
def telegram_bildirishnoma(user_id, chat_id, matn, klaviatura=None):
    """Ariza holati o'zgargani haqida bitta foydalanuvchiga Telegram xabari."""
    if not bildirishnomalar._yubor_va_tekshir(user_id, chat_id, matn, klaviatura):
        raise TelegramVaqtinchalikXato(f"Foydalanuvchi {user_id}: xabar yetmadi, qayta urinib ko'riladi")
