"""Brauzer uchun refresh token HttpOnly cookie'da saqlanadi.

Nega: localStorage'dagi tokenni sahifadagi har qanday JavaScript o'qiy oladi. Saytda XSS chiqsa, uzoq muddatli
(7 kunlik) refresh token o'g'irlanib, hujumchi foydalanuvchi nomidan uzoq vaqt ishlay olardi. HttpOnly cookie'ni
JavaScript umuman ko'rmaydi: XSS bo'lsa ham faqat qisqa muddatli (30 daqiqalik) access token xavf ostida qoladi.

- Cookie faqat /api/v1/auth/ yo'liga yuboriladi (boshqa so'rovlarga qo'shilmaydi).
- SameSite=Lax: boshqa saytdan yuborilgan POST so'roviga cookie qo'shilmaydi (CSRF'dan himoya).
- Brauzer bo'lmagan mijozlar (MCP server, Swagger, mobil ilova) avvalgidek refresh'ni JSON'da olib, body'da yuboradi.
"""
from django.conf import settings

YOL = '/api/v1/auth/'


def refresh_cookie_qoy(javob, refresh):
    javob.set_cookie(
        settings.REFRESH_COOKIE_NOMI,
        refresh,
        max_age=int(settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'].total_seconds()),
        path=YOL,
        secure=settings.REFRESH_COOKIE_SECURE,
        httponly=True,
        samesite='Lax',
    )
    return javob


def refresh_cookie_ochir(javob):
    javob.delete_cookie(settings.REFRESH_COOKIE_NOMI, path=YOL, samesite='Lax')
    return javob


def cookiedagi_refresh(request):
    return request.COOKIES.get(settings.REFRESH_COOKIE_NOMI, '')
