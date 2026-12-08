"""AI yordamchi vazifalari. Alohida "ai" navbatida bajariladi (CELERY_TASK_ROUTES)."""
from celery import shared_task

from . import services


# Qayta urinish yo'q: Claude xatosida mijozga javob baribir boradi ("hozir javob bera olmayapman"),
# qayta urinilsa mijoz bir savolga ikki marta javob olishi mumkin edi.
# Claude har bir chaqiruvni AI_TIMEOUT (20 s) kutadi, asboblar bilan 4 qadamgacha — 100 soniya yetarli.
@shared_task(soft_time_limit=100, time_limit=120)
def ai_javob(chat_id, matn):
    """Telegram'dagi xabarga Claude javobini tayyorlab, yuboradi."""
    services._javob_tayyorla_va_yubor(chat_id, matn)
