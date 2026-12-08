"""Testlar uchun sozlamalar: tez va tashqi muhitga bog'liq emas."""
import os

# CI serverida (GitHub Actions va h.k.) .env fayli bo'lmaydi. base.py esa SECRET_KEY'ni majburiy talab qiladi,
# shuning uchun testlar uchun vaqtinchalik kalit beriladi (SECRET_KEY muhitda berilgan bo'lsa, o'shasi olinadi).
os.environ.setdefault('SECRET_KEY', 'faqat-testlar-uchun-maxfiy-kalit-0123456789abcdef')

from .base import *  # noqa: E402,F403
from .base import env  # noqa: E402

DEBUG = False

# Parolni hash qilish ataylab sekin (brute force'dan himoya). Testlarda bu kerak emas:
# MD5 bilan testlar bir necha barobar tezroq ishlaydi.
PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']

# Odatda xotiradagi SQLite (tez). CI'da esa TEST_DATABASE_URL orqali haqiqiy PostgreSQL beriladi:
# select_for_update (bir vaqtdagi so'rovlardan himoya) va CHECK cheklovlari SQLite'da to'liq sinalmaydi.
DATABASES = {
    'default': env.db('TEST_DATABASE_URL', default='sqlite://:memory:'),
}

MAILERS = {
    'default': {
        'BACKEND': 'django.core.mail.backends.locmem.EmailBackend',
    },
}

# Testlar haqiqiy Telegram'ga murojaat qilmasligi kerak (.env'da token bo'lsa ham).
# Bot bilan bog'liq testlar bu sozlamalarni override_settings orqali o'zi yoqadi.
# Testlarda yuklangan rasmlar loyiha papkasiga emas, vaqtinchalik papkaga tushadi
import tempfile  # noqa: E402

MEDIA_ROOT = tempfile.mkdtemp(prefix='usta-test-media-')

TELEGRAM_BOT_TOKEN = ''
TELEGRAM_BOT_USERNAME = ''
TELEFON_TASDIQLASH = False
BILDIRISHNOMA_FONDA = False  # testlarda xabar darhol (bir oqimda) yuboriladi
FRONTEND_URL = ''
ANTHROPIC_API_KEY = ''  # AI testlari Claude'ni mock qiladi va kalitni o'zi beradi
ADMIN_TELEGRAM = ''
BOT_NOMI = 'Usta'
KLIENT_IP_SARLAVHALARI = []  # .env'dagi qiymatga bog'liq bo'lmasin

# Testlar Redis va Celery broker'iga bog'liq emas (.env'da REDIS_URL bo'lsa ham)
CACHES = {'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}}
CELERY_BROKER_URL = 'memory://'
CELERY_YOQILGAN = False  # Celery'ni tekshiradigan testlar override_settings orqali o'zi yoqadi
CELERY_TASK_ALWAYS_EAGER = True  # .delay() chaqirilsa, vazifa shu joyning o'zida bajariladi
CELERY_TASK_EAGER_PROPAGATES = True
