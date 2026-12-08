"""Brauzer uchun refresh token HttpOnly cookie'da: kirish, yangilash, chiqish."""
from django.conf import settings
from django.core.cache import cache
from rest_framework.test import APITestCase

from apps.core.testing import PAROL, foydalanuvchi_yarat

LOGIN = '/api/v1/auth/login/'
REFRESH = '/api/v1/auth/refresh/'
LOGOUT = '/api/v1/auth/logout/'
ME = '/api/v1/auth/me/'
NOM = settings.REFRESH_COOKIE_NOMI


class RefreshCookieTest(APITestCase):
    def setUp(self):
        cache.clear()
        foydalanuvchi_yarat('+998901112200')

    def kirish(self):
        return self.client.post(LOGIN, {'telefon': '+998901112200', 'password': PAROL}, format='json')

    def test_kirganda_httponly_cookie_qoyiladi(self):
        javob = self.kirish()
        cookie = javob.cookies[NOM]
        self.assertEqual(cookie.value, javob.data['refresh'])
        self.assertTrue(cookie['httponly'])
        self.assertEqual(cookie['samesite'], 'Lax')
        self.assertEqual(cookie['path'], '/api/v1/auth/')

    def test_cookie_bilan_yangilash_refreshni_bodyda_bermaydi(self):
        self.kirish()  # test klient cookie'ni o'zi saqlaydi, xuddi brauzer kabi
        eski = self.client.cookies[NOM].value
        javob = self.client.post(REFRESH, {}, format='json')
        self.assertEqual(javob.status_code, 200)
        self.assertIn('access', javob.data)
        self.assertNotIn('refresh', javob.data)  # JavaScript refresh tokenni hech qachon ko'rmaydi
        self.assertNotEqual(javob.cookies[NOM].value, eski)  # rotatsiya: yangisi cookie'da
        # Yangi access token ishlaydi
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {javob.data['access']}")
        self.assertEqual(self.client.get(ME).status_code, 200)

    def test_cookiesiz_yangilash_401(self):
        javob = self.client.post(REFRESH, {}, format='json')
        self.assertEqual(javob.status_code, 401)

    def test_eski_cookie_qayta_ishlamaydi_va_tozalanadi(self):
        self.kirish()
        eski = self.client.cookies[NOM].value
        self.client.post(REFRESH, {}, format='json')  # eski token qora ro'yxatga tushdi
        self.client.cookies[NOM] = eski
        javob = self.client.post(REFRESH, {}, format='json')
        self.assertEqual(javob.status_code, 401)
        self.assertEqual(javob.cookies[NOM].value, '')  # brauzerdagi cookie o'chiriladi

    def test_chiqishda_cookie_ochadi_va_token_bekor_boladi(self):
        self.kirish()
        token = self.client.cookies[NOM].value
        javob = self.client.post(LOGOUT, {}, format='json')
        self.assertEqual(javob.status_code, 200)
        self.assertEqual(javob.cookies[NOM].value, '')
        # O'g'irlangan nusxasi ham endi ishlamaydi
        self.assertEqual(self.client.post(REFRESH, {'refresh': token}, format='json').status_code, 401)

    def test_bodydagi_refresh_avvalgidek_ishlaydi(self):
        # MCP server va boshqa brauzer bo'lmagan mijozlar uchun
        refresh = self.kirish().data['refresh']
        self.client.cookies.clear()
        javob = self.client.post(REFRESH, {'refresh': refresh}, format='json')
        self.assertEqual(javob.status_code, 200)
        self.assertIn('refresh', javob.data)
