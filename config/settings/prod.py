from .base import *  # noqa
from .base import ALLOWED_HOSTS, CSRF_TRUSTED_ORIGINS, MIDDLEWARE, env

DEBUG = False

# --- Render.com ---
# Render har bir servisga avtomatik domen beradi (masalan usta-api.onrender.com) va uni
# RENDER_EXTERNAL_HOSTNAME o'zgaruvchisida uzatadi. Uni qo'lda yozmaslik uchun shu yerda qo'shamiz.
RENDER_EXTERNAL_HOSTNAME = env('RENDER_EXTERNAL_HOSTNAME', default='')
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
    CSRF_TRUSTED_ORIGINS.append(f'https://{RENDER_EXTERNAL_HOSTNAME}')

# --- Statik fayllar (WhiteNoise) ---
# Development'da statik fayllarni runserver o'zi beradi. Production'da esa gunicorn buni qilmaydi,
# shuning uchun WhiteNoise middleware'i qo'shiladi (SecurityMiddleware'dan keyin turishi shart).
MIDDLEWARE.insert(MIDDLEWARE.index('django.middleware.security.SecurityMiddleware') + 1,
                  'whitenoise.middleware.WhiteNoiseMiddleware')

# Fayl nomiga hash qo'shiladi (style.css → style.4f2a1b.css) va gzip/brotli bilan siqiladi.
# Shunda brauzer faylni uzoq muddat keshlaydi, fayl o'zgarsa nomi ham o'zgaradi.
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage'},
}

# --- Yuklangan rasmlar ombori ---
# Render (va ko'p bulut xostinglar) fayl tizimi vaqtinchalik: servis qayta ishga tushganda, deploy bo'lganda
# yoki bepul tarifda uxlab qolganda diskka yozilgan rasmlar yo'qoladi. Shuning uchun production'da rasmlar
# S3-mos tashqi omborda saqlanadi (Cloudflare R2, AWS S3, Backblaze B2 ...). S3_BUCKET berilmasa — lokal disk.
S3_BUCKET = env('S3_BUCKET', default='')
if S3_BUCKET:
    STORAGES['default'] = {
        'BACKEND': 'storages.backends.s3.S3Storage',
        'OPTIONS': {
            'bucket_name': S3_BUCKET,
            'endpoint_url': env('S3_ENDPOINT_URL', default=None),  # R2: https://<account_id>.r2.cloudflarestorage.com
            'access_key': env('S3_ACCESS_KEY_ID'),
            'secret_key': env('S3_SECRET_ACCESS_KEY'),
            'region_name': env('S3_REGION', default='auto'),
            'signature_version': 's3v4',
            'default_acl': None,
            'file_overwrite': False,
            # Ombor yopiq (private) qoladi: har bir rasm manzili imzolangan va vaqtinchalik.
            # Ariza rasmlarida mijozning uyi ko'rinadi — ular ochiq internetda turmasligi kerak.
            'querystring_auth': True,
            'querystring_expire': env.int('S3_URL_MUDDATI', default=60 * 60 * 6),
            'object_parameters': {'CacheControl': 'private, max-age=21600'},
        },
    }

# --- Xavfsizlik ---
# Serverda HTTPS odatda reverse proxy'da (nginx, Traefik) tugaydi va Django'ga oddiy HTTP keladi.
# Proxy "asl so'rov HTTPS edi" degan sarlavhani qo'shadi, Django unga ishonadi.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Render doim Cloudflare ortida: Cloudflare mijozning haqiqiy IP'sini shu sarlavhalarga o'zi yozadi va mijoz ularni
# o'zgartira olmaydi. X-Forwarded-For'ga esa ishonib bo'lmaydi (Render uni tozalamaydi). Boshqa xostingda
# (Cloudflare'siz) KLIENT_IP_SARLAVHALARI= deb bo'sh qoldiring.
KLIENT_IP_SARLAVHALARI = env.list('KLIENT_IP_SARLAVHALARI', default=['True-Client-IP', 'CF-Connecting-IP'])

# Docker'da lokal sinov uchun HTTPS=False qilinadi, haqiqiy serverda True qoladi.
HTTPS = env.bool('HTTPS', default=True)
SECURE_SSL_REDIRECT = HTTPS
# Docker healthcheck container ichidan oddiy HTTP orqali so'raydi, uni HTTPS'ga yo'naltirmaymiz
SECURE_REDIRECT_EXEMPT = [r'^health/$']
SESSION_COOKIE_SECURE = HTTPS
CSRF_COOKIE_SECURE = HTTPS
REFRESH_COOKIE_SECURE = HTTPS
SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30 if HTTPS else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = HTTPS
SECURE_CONTENT_TYPE_NOSNIFF = True

# --- Loglar ---
# Container'da loglar faylga emas, stdout'ga yoziladi: `docker compose logs` ularni ko'rsatadi.
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'oddiy': {'format': '{asctime} {levelname} {name}: {message}', 'style': '{'},
    },
    'handlers': {
        'console': {'class': 'logging.StreamHandler', 'formatter': 'oddiy'},
    },
    'root': {'handlers': ['console'], 'level': env('LOG_LEVEL', default='INFO')},
}

# --- Email (SMTP) ---
MAILERS = {
    'default': {
        'BACKEND': 'django.core.mail.backends.smtp.EmailBackend',
        'OPTIONS': {
            'host': env('EMAIL_HOST', default='localhost'),
            'port': env.int('EMAIL_PORT', default=587),
            'username': env('EMAIL_HOST_USER', default=''),
            'password': env('EMAIL_HOST_PASSWORD', default=''),
            'use_tls': env.bool('EMAIL_USE_TLS', default=True),
        },
    },
}
