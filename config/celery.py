"""Celery: fon vazifalari (Telegram bildirishnomalari) va rejali vazifalar (Celery Beat).

Ishga tushirish (docker-compose buni o'zi qiladi):
    celery -A config worker -l info
    celery -A config beat -l info

Sozlamalar config/settings/*.py dagi CELERY_ bilan boshlanadigan qiymatlardan olinadi,
vazifalar esa har bir ilovaning tasks.py faylidan avtomatik topiladi.
"""
import os

from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.dev')

app = Celery('usta')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
