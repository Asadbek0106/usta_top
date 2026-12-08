from datetime import timedelta
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import environ
from celery.schedules import crontab
from django.templatetags.static import static
from django.urls import reverse_lazy

BASE_DIR = Path(__file__).resolve().parent.parent.parent

env = environ.Env()
environ.Env.read_env(BASE_DIR / '.env')

SECRET_KEY = env('SECRET_KEY')
DEBUG = env.bool('DEBUG', default=False)
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=[])
CSRF_TRUSTED_ORIGINS = env.list('CSRF_TRUSTED_ORIGINS', default=[])

DJANGO_APPS = [
    # Admin panel mavzusi: django.contrib.admin'dan OLDIN turishi shart (shablonlarini almashtiradi)
    'unfold',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

THIRD_PARTY_APPS = [
    'rest_framework',
    'rest_framework_simplejwt.token_blacklist',
    'drf_spectacular',
    'django_filters',

]

LOCAL_APPS = [
    'apps.core',
    'apps.accounts',
    'apps.ustalar',
    'apps.arizalar',
    'apps.yordamchi',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'apps.core.middleware.SorovHajmiCheklovi',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'apps.core.middleware.KirishSahifalariCheklovi',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': env.db('DATABASE_URL', default=f'sqlite:///{BASE_DIR / "db.sqlite3"}'),
}
DATABASES['default']['CONN_MAX_AGE'] = env.int('DB_CONN_MAX_AGE', default=60)
DATABASES['default']['CONN_HEALTH_CHECKS'] = True

# --- Redis: umumiy kesh ---
# Kesh so'rovlar cheklovi (DRF throttling) va admin login cheklovi hisoblagichlarini saqlaydi.
# Xotiradagi kesh (LocMem) har bir gunicorn jarayonida alohida: 2 ta worker'da limitlar amalda 2 baravar
# oshib ketadi, server qayta ishga tushganda esa nolga tushadi. Redis'da hisoblagich hamma jarayonlar uchun bitta.
# REDIS_URL berilmasa (lokal ishlab chiqish, Render bepul tarifi) — avvalgidek xotiradagi kesh.
REDIS_URL = env('REDIS_URL', default='')
if REDIS_URL:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.redis.RedisCache',
            'LOCATION': REDIS_URL,
            'KEY_PREFIX': 'usta',
        },
    }
else:
    CACHES = {
        'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'},
    }

AUTH_USER_MODEL = 'accounts.User'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'uz'
TIME_ZONE = 'Asia/Tashkent'
USE_I18N = True
# Admin panel (unfold) matnlarining o'zbekcha tarjimasi: locale/uz/LC_MESSAGES/django.po
LOCALE_PATHS = [BASE_DIR / 'locale']
USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Foydalanuvchi yuklagan fayllar (arizaga biriktirilgan rasmlar)
MEDIA_URL = '/media/'
MEDIA_ROOT = Path(env('MEDIA_ROOT', default=str(BASE_DIR / 'media')))
# Bitta arizaga nechta rasm va har biri necha MB gacha bo'lishi mumkin
ARIZA_RASM_SONI = 5
ARIZA_RASM_HAJMI_MB = 5
# Rasmdagi piksellar soni chegarasi. Fayl hajmi kichik bo'lsa ham (bir rangli 150 KB PNG) 12000x12000 rasm
# xotirada 1 GB dan ko'p joy oladi va serverni to'xtatadi. 40 Mpx — eng yaxshi telefon kamerasidan ham katta.
RASM_MAX_PIKSEL = 40_000_000
# Butun so'rov hajmi (portfolio: 10 ta rasm x 5 MB + matn). Undan kattasi o'qilmasdan rad etiladi
SOROV_HAJMI_MB = 55
# Admin panel va /api-auth/ login'i: (urinishlar soni, necha soniya ichida) — IP va telefon raqam bo'yicha alohida
ADMIN_KIRISH_CHEKLOVI = (10, 15 * 60)
# Mijoz IP'si qaysi sarlavhalardan olinadi (birinchisi to'g'ri IP bo'lsa, o'sha). Bo'sh bo'lsa — REMOTE_ADDR.
# Bu sarlavhalarni faqat ularni o'zi yozadigan proksi (Cloudflare) ortida yoqing: aks holda ularni soxtalash mumkin.
KLIENT_IP_SARLAVHALARI = env.list('KLIENT_IP_SARLAVHALARI', default=[])
# Usta portfoliosi: bitta ishda nechta rasm, bitta ustada nechta ish
PORTFOLIO_RASM_SONI = 10
PORTFOLIO_ISH_SONI = 30

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ],
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'EXCEPTION_HANDLER': 'apps.core.exceptions.custom_exception_handler',
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
    ],
    'DEFAULT_PAGINATION_CLASS': 'apps.core.pagination.StandardPagination',
    # Umumiy cheklov: bitta IP (anonim) yoki bitta foydalanuvchi daqiqasiga shuncha so'rov yubora oladi
    # IP X-Forwarded-For'dan emas, ishonchli manbadan olinadi: apps/core/throttling.py
    'DEFAULT_THROTTLE_CLASSES': [
        'apps.core.throttling.AnonCheklov',
        'apps.core.throttling.FoydalanuvchiCheklov',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '60/minute',
        'user': '300/minute',
        'auth': '5/minute',
        'login_telefon': '10/hour',  # bitta raqamga: IP'ni almashtirib parol terishdan himoya
        'ariza': '20/hour',
    },
}

# --- JWT ---
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=30),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    'AUTH_HEADER_TYPES': ('Bearer',),
}

# Brauzerdagi refresh token HttpOnly cookie'da (apps/accounts/cookie.py). Secure: faqat HTTPS orqali yuboriladi
# (prod.py'da HTTPS sozlamasiga bog'lanadi; lokal http://localhost'da DEBUG bo'lgani uchun o'chiq).
REFRESH_COOKIE_NOMI = 'usta_refresh'
REFRESH_COOKIE_SECURE = not DEBUG

# --- Swagger / OpenAPI ---
SPECTACULAR_SETTINGS = {
    'TITLE': 'Usta API',
    'DESCRIPTION': "Ustalarni topish va ularga ariza qoldirish platformasi",
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'SCHEMA_PATH_PREFIX': r'/api/v[0-9]',
    'COMPONENT_SPLIT_REQUEST': True,
    # Ariza.status va ArizaTarixi.eski/yangi_status bitta tanlovlar to'plami: sxemada bitta nom bilan chiqadi
    'ENUM_NAME_OVERRIDES': {
        'ArizaStatusEnum': 'apps.arizalar.models.Ariza.Status',
    },
    'SWAGGER_UI_SETTINGS': {
        'persistAuthorization': True,
    },
}

# --- Telegram bot (ro'yxatdan o'tishda telefon raqamni tasdiqlash) ---
# Token BotFather'dan olinadi. Token berilmasa (lokal ishlab chiqish, testlar) tasdiqlash o'chiq turadi
# va ro'yxatdan o'tish avvalgidek kodsiz ishlaydi.
TELEGRAM_BOT_TOKEN = env('TELEGRAM_BOT_TOKEN', default='')
TELEGRAM_BOT_USERNAME = env('TELEGRAM_BOT_USERNAME', default='').lstrip('@')
TELEFON_TASDIQLASH = env.bool('TELEFON_TASDIQLASH', default=bool(TELEGRAM_BOT_TOKEN))
# Kod qancha vaqt amal qiladi va bitta kodni necha marta noto'g'ri kiritish mumkin
TASDIQ_KOD_MUDDATI = timedelta(minutes=10)
TASDIQ_KOD_URINISHLAR = 5
# Ariza bildirishnomalarida "Arizani ochish" tugmasi shu manzilga olib boradi (masalan https://usta.uz).
# Telegram faqat https havolani tugma qiladi, shuning uchun lokalda tugma chiqmaydi.
FRONTEND_URL = env('FRONTEND_URL', default='')
# Xabar fonda yuboriladi: Telegram sekin javob bersa ham sayt kutib qolmaydi.
# Celery yoqilgan bo'lsa — Celery vazifasi (xato bo'lsa qayta urinadi), aks holda — alohida oqim (thread).
BILDIRISHNOMA_FONDA = True
# Bot va saytning ko'rinadigan nomi, muammo bo'lsa yo'naltiriladigan admin (@siz, masalan usta_admin)
BOT_NOMI = env('BOT_NOMI', default='Usta')
ADMIN_TELEGRAM = env('ADMIN_TELEGRAM', default='').lstrip('@')

# --- Celery: fon vazifalari va rejali vazifalar ---
# Broker — vazifalar navbati. U keshdan alohida Redis bazasida turadi: kesh tozalansa (cache.clear() — FLUSHDB),
# navbatdagi vazifalar ham o'chib ketmasin. CELERY_BROKER_URL berilmasa, REDIS_URL'ning 1-bazasi olinadi.
# Broker ham, Redis ham bo'lmasa Celery o'chiq: bildirishnomalar avvalgidek thread'da ketadi.


def _redis_bazasi(url, raqam):
    """redis://host:6379/0 → redis://host:6379/<raqam> (parol va ?parametrlar saqlanadi)."""
    qismlar = urlsplit(url)
    return urlunsplit(qismlar._replace(path=f'/{raqam}'))


CELERY_BROKER_URL = env('CELERY_BROKER_URL', default=_redis_bazasi(REDIS_URL, 1) if REDIS_URL else '')
CELERY_YOQILGAN = env.bool('CELERY_YOQILGAN', default=bool(CELERY_BROKER_URL))
CELERY_TIMEZONE = TIME_ZONE
CELERY_TASK_IGNORE_RESULT = True  # vazifa natijalari kerak emas: result backend ishlatilmaydi
# Vazifa bajarib bo'lingandan keyin tasdiqlanadi: worker o'rtada o'chib qolsa, vazifa yo'qolmaydi
CELERY_TASK_ACKS_LATE = True
CELERY_TASK_REJECT_ON_WORKER_LOST = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TIME_LIMIT = 120  # soniya: osilib qolgan vazifa majburan to'xtatiladi
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
# AI javoblari (5–15 soniya) alohida navbatda: ular ko'payib ketsa ham bildirishnomalar kechikmaydi.
# Worker ikkala navbatni ham tinglaydi: celery -A config worker -Q celery,ai
CELERY_TASK_ROUTES = {
    'apps.yordamchi.tasks.*': {'queue': 'ai'},
}

# Eskirgan tasdiqlash kodlari shuncha vaqtdan keyin bazadan o'chiriladi (kod 10 daqiqa amal qiladi,
# "10 daqiqada 3 ta kod" cheklovi ham shu yozuvlarga qaraydi — bir kun bemalol yetadi)
TASDIQ_KOD_SAQLASH = timedelta(days=1)

# Celery Beat jadvali (Toshkent vaqti bilan). Ishga tushirish: celery -A config beat
CELERY_BEAT_SCHEDULE = {
    'eski-tasdiq-kodlarini-tozalash': {
        'task': 'apps.accounts.tasks.eski_tasdiq_kodlarini_tozala',
        'schedule': crontab(hour=3, minute=0),
    },
    'eskirgan-jwt-tokenlarni-tozalash': {
        'task': 'apps.accounts.tasks.eskirgan_tokenlarni_tozala',
        'schedule': crontab(hour=3, minute=30),
    },
}

# --- AI yordamchi (botga yozilgan oddiy matnga Claude javob beradi) ---
# Kalit berilmasa yordamchi o'chiq: bot faqat kod va bildirishnomalar bilan ishlaydi.
ANTHROPIC_API_KEY = env('ANTHROPIC_API_KEY', default='')
AI_MODEL = env('AI_MODEL', default='claude-haiku-5-5')
AI_MAX_TOKENS = 600
AI_TIMEOUT = 20  # soniya: Claude javob bermasa, mijozga xato xabari boradi
AI_TARIX_UZUNLIGI = 10  # har chat uchun bazada saqlanadigan oxirgi xabarlar
AI_SOATLIK_CHEGARA = env.int('AI_SOATLIK_CHEGARA', default=20)  # bitta chat soatiga nechta savol bera oladi
AI_XABAR_UZUNLIGI = 1000


# --- Admin panel (django-unfold) ---
# /admin/login/ to'g'ridan-to'g'ri ochilganda kirgandan keyin Django /accounts/profile/ ga (404) yuboradi
LOGIN_REDIRECT_URL = reverse_lazy('admin:index')

UNFOLD = {
    'SITE_TITLE': "Usta admin",
    'SITE_HEADER': "Usta",
    'SITE_SUBHEADER': "Boshqaruv paneli",
    'SITE_SYMBOL': 'handyman',  # Material Symbols nomi
    'SITE_URL': FRONTEND_URL or '/',
    'SHOW_HISTORY': True,
    'SHOW_VIEW_ON_SITE': False,
    'SHOW_BACK_BUTTON': True,
    'ENVIRONMENT': 'apps.core.admin_panel.muhit',
    'DASHBOARD_CALLBACK': 'apps.core.admin_panel.dashboard',
    'STYLES': [lambda request: static('core/admin.css')],
    'COLORS': {
        # Saytdagi indigo rang (#26406b = 700) asosida
        'primary': {
            '50': '#eef2f8',
            '100': '#dbe3f0',
            '200': '#b9c8e1',
            '300': '#8ea6cc',
            '400': '#6382b4',
            '500': '#44649a',
            '600': '#33507f',
            '700': '#26406b',
            '800': '#1f3557',
            '900': '#192a45',
            '950': '#0f1a2c',
        },
    },
    'SIDEBAR': {
        'show_search': True,
        'show_all_applications': False,
        'navigation': [
            {
                'title': "Asosiy",
                'items': [
                    {'title': "Dashboard", 'icon': 'dashboard', 'link': reverse_lazy('admin:index')},
                ],
            },
            {
                'title': "Platforma",
                'items': [
                    {
                        'title': "Ustalar",
                        'icon': 'engineering',
                        'link': reverse_lazy('admin:ustalar_usta_changelist'),
                        # Tasdiq kutayotgan ustalar soni (0 bo'lsa ko'rinmaydi)
                        'badge': 'apps.core.admin_panel.tasdiq_kutayotganlar',
                    },
                    {
                        'title': "Arizalar",
                        'icon': 'assignment',
                        'link': reverse_lazy('admin:arizalar_ariza_changelist'),
                        'badge': 'apps.core.admin_panel.yangi_arizalar',
                    },
                    {'title': "Sharhlar", 'icon': 'reviews', 'link': reverse_lazy('admin:arizalar_sharh_changelist')},
                    {
                        'title': "Sevimlilar",
                        'icon': 'favorite',
                        'link': reverse_lazy('admin:ustalar_sevimli_changelist'),
                    },
                ],
            },
            {
                'title': "Ma'lumotnomalar",
                'collapsible': True,
                'items': [
                    {
                        'title': "Kategoriyalar",
                        'icon': 'category',
                        'link': reverse_lazy('admin:ustalar_kategoriya_changelist'),
                    },
                    {
                        'title': "Shaharlar",
                        'icon': 'location_city',
                        'link': reverse_lazy('admin:ustalar_shahar_changelist'),
                    },
                ],
            },
            {
                'title': "Foydalanuvchilar",
                'collapsible': True,
                'items': [
                    {
                        'title': "Foydalanuvchilar",
                        'icon': 'person',
                        'link': reverse_lazy('admin:accounts_user_changelist'),
                    },
                    {
                        'title': "Guruhlar",
                        'icon': 'group',
                        'link': reverse_lazy('admin:auth_group_changelist'),
                        'permission': lambda request: request.user.is_superuser,
                    },
                    {
                        'title': "Telegram kodlari",
                        'icon': 'sms',
                        'link': reverse_lazy('admin:accounts_telefontasdiq_changelist'),
                        'permission': lambda request: request.user.is_superuser,
                    },
                ],
            },
        ],
    },
}
