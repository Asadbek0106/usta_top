"""Tizimga kirgan foydalanuvchi parolini o'zgartirishi."""
from django.core.cache import cache
from rest_framework.test import APITestCase

from apps.core.testing import PAROL, foydalanuvchi_yarat

LOGIN = '/api/v1/auth/login/'
REFRESH = '/api/v1/auth/refresh/'
OZGARTIRISH = '/api/v1/auth/parol-ozgartirish/'
YANGI = 'Yangi-Mustahkam-Parol-91'


class ParolOzgartirishTest(APITestCase):
    def setUp(self):
        cache.clear()
        self.user = foydalanuvchi_yarat('+998901110000')
        self.tokenlar = self.client.post(LOGIN, {'telefon': '+998901110000', 'password': PAROL}, format='json').data
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.tokenlar['access']}")

    def ozgartir(self, eski=PAROL, yangi=YANGI, takror=None):
        return self.client.post(
            OZGARTIRISH, {'eski_parol': eski, 'password': yangi, 'password2': takror or yangi}, format='json',
        )

    def test_parol_ozgaradi_va_yangi_tokenlar_beriladi(self):
        javob = self.ozgartir()
        self.assertEqual(javob.status_code, 200, javob.data)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(YANGI))
        self.assertIn('refresh', javob.data['tokens'])
        # Yangi refresh token ishlaydi
        self.assertEqual(self.client.post(REFRESH, {'refresh': javob.data['tokens']['refresh']}).status_code, 200)

    def test_boshqa_qurilmalardagi_sessiyalar_yopiladi(self):
        self.ozgartir()
        eski_refresh = self.client.post(REFRESH, {'refresh': self.tokenlar['refresh']})
        self.assertEqual(eski_refresh.status_code, 401)

    def test_eski_parol_notogri(self):
        javob = self.ozgartir(eski='notogri-parol')
        self.assertEqual(javob.status_code, 400)
        self.assertIn('eski_parol', javob.data)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(PAROL))

    def test_parollar_mos_kelmasa(self):
        self.assertIn('password2', self.ozgartir(takror='Boshqa-Parol-55').data)

    def test_yangi_parol_eskisiga_teng_bolmasin(self):
        self.assertIn('password', self.ozgartir(yangi=PAROL).data)

    def test_kuchsiz_parol_qabul_qilinmaydi(self):
        self.assertIn('password', self.ozgartir(yangi='12345678').data)

    def test_kirmagan_foydalanuvchi_ozgartira_olmaydi(self):
        self.client.credentials()
        self.assertEqual(self.ozgartir().status_code, 401)
