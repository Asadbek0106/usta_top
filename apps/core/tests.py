import os
from io import StringIO
from unittest.mock import patch

from django.core.cache import cache
from django.core.management import CommandError, call_command
from django.db.utils import OperationalError
from django.test import TestCase, override_settings
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.arizalar.models import Ariza, ArizaTarixi, Sharh
from apps.ustalar.models import Ish, Usta

from .testing import BaseAPITestCase, ariza_yarat, foydalanuvchi_yarat


class DemoDataTest(TestCase):
    @override_settings(DEBUG=True)
    def test_demo_malumotlar_yaratiladi(self):
        call_command('demo_data', stdout=StringIO())
        self.assertEqual(Usta.objects.count(), 10)
        self.assertEqual(User.objects.count(), 15)
        self.assertEqual(Ariza.objects.count(), 60)
        # Har bir arizaning tarixi bor va u "yangi" holatdan boshlanadi
        self.assertEqual(ArizaTarixi.objects.filter(eski_status='').count(), 60)
        # Portfolio: rasmli ishlar, ba'zilari bajarilgan arizaga bog'langan
        self.assertTrue(Ish.objects.exists())
        self.assertFalse(Ish.objects.filter(rasmlar__isnull=True).exists())
        self.assertTrue(Ish.objects.filter(ariza__isnull=False).exists())

    @override_settings(DEBUG=True)
    def test_qayta_ishga_tushirganda_dublikat_qilmaydi(self):
        call_command('demo_data', stdout=StringIO())
        def sonlar():
            return (User.objects.count(), Usta.objects.count(), Ariza.objects.count(), Sharh.objects.count(),
                    Ish.objects.count())

        oldin = sonlar()
        call_command('demo_data', stdout=StringIO())
        self.assertEqual(oldin, sonlar())

    @override_settings(DEBUG=False)
    def test_productionda_ishlamaydi(self):
        with self.assertRaises(CommandError):
            call_command('demo_data', stdout=StringIO())
        self.assertEqual(User.objects.count(), 0)

class HealthTest(TestCase):
    def test_hammasi_joyida(self):
        javob = self.client.get('/health/')
        self.assertEqual(javob.status_code, 200)
        self.assertEqual(javob.json(), {'status': 'ok', 'database': 'ok'})

    def test_baza_ishlamasa_503(self):
        with patch('apps.core.views.connection.cursor', side_effect=OperationalError):
            javob = self.client.get('/health/')
        self.assertEqual(javob.status_code, 503)


class EnsureSuperuserTest(TestCase):
    MUHIT = {'DJANGO_SUPERUSER_TELEFON': '+998 90 115 40 55', 'DJANGO_SUPERUSER_PASSWORD': 'Admin-Parol-2026'}

    def ishga_tushir(self, muhit=None):
        with patch.dict(os.environ, muhit if muhit is not None else self.MUHIT, clear=False):
            call_command('ensure_superuser', stdout=StringIO(), stderr=StringIO())

    def test_yangi_superuser_yaratiladi(self):
        self.ishga_tushir()
        user = User.objects.get(telefon='+998901154055')
        self.assertTrue(user.is_superuser and user.is_staff)
        self.assertTrue(user.check_password('Admin-Parol-2026'))

    def test_oddiy_foydalanuvchi_superuser_qilinadi(self):
        foydalanuvchi_yarat('+998901154055')
        self.ishga_tushir()
        user = User.objects.get(telefon='+998901154055')
        self.assertTrue(user.is_superuser and user.is_staff)
        self.assertTrue(user.check_password('Admin-Parol-2026'))

    def test_mavjud_superuser_paroli_ozgarmaydi(self):
        User.objects.create_superuser('+998901154055', 'Admin-Panelda-Ozgargan-1')
        self.ishga_tushir()
        self.assertTrue(User.objects.get().check_password('Admin-Panelda-Ozgargan-1'))

    def test_ozgaruvchilarsiz_hech_narsa_qilmaydi(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop('DJANGO_SUPERUSER_TELEFON', None)
            os.environ.pop('DJANGO_SUPERUSER_PASSWORD', None)
            call_command('ensure_superuser', stdout=StringIO())
        self.assertFalse(User.objects.exists())

    def test_notogri_telefon_xato_bermaydi(self):
        self.ishga_tushir({'DJANGO_SUPERUSER_TELEFON': '12345', 'DJANGO_SUPERUSER_PASSWORD': 'x'})
        self.assertFalse(User.objects.exists())


class AdminPanelTest(BaseAPITestCase):
    """Admin panel (unfold) sahifalari xatosiz ochiladi va dashboard to'g'ri hisoblaydi."""

    def setUp(self):
        super().setUp()
        self.admin = User.objects.create_superuser('+998909999999', 'Kuchli-Parol-77', first_name='Admin')
        self.client.force_login(self.admin)
        self.ariza = ariza_yarat(mijoz=self.mijoz, usta=self.usta, kategoriya=self.santexnik)
        Usta.objects.filter(pk=self.begona_usta.pk).update(tasdiqlangan=False)

    def test_dashboard(self):
        javob = self.client.get('/admin/')
        self.assertEqual(javob.status_code, 200)
        self.assertContains(javob, 'Assalomu alaykum, Admin')
        self.assertContains(javob, 'Tasdiq kutayotgan ustalar')
        self.assertEqual(javob.context['holatlar'][0]['soni'], 1)  # 1 ta yangi ariza
        self.assertEqual([u.pk for u in javob.context['kutayotganlar']], [self.begona_usta.pk])

    def test_barcha_royxat_va_forma_sahifalari_ochiladi(self):
        sahifalar = [
            'accounts/user', 'accounts/telefontasdiq', 'auth/group',
            'ustalar/usta', 'ustalar/kategoriya', 'ustalar/shahar', 'ustalar/sevimli',
            'arizalar/ariza', 'arizalar/sharh',
            'token_blacklist/outstandingtoken', 'token_blacklist/blacklistedtoken',
        ]
        for sahifa in sahifalar:
            with self.subTest(sahifa=sahifa):
                self.assertEqual(self.client.get(f'/admin/{sahifa}/').status_code, 200)
        for url in [
            '/admin/accounts/user/add/',
            f'/admin/accounts/user/{self.mijoz.pk}/change/',
            f'/admin/ustalar/usta/{self.usta.pk}/change/',
            f'/admin/arizalar/ariza/{self.ariza.pk}/change/',
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_usta_sahifasidagi_tasdiqlash_tugmasi(self):
        javob = self.client.get(f'/admin/ustalar/usta/{self.begona_usta.pk}/tasdiqlash/')
        self.assertEqual(javob.status_code, 302)
        self.begona_usta.refresh_from_db()
        self.assertTrue(self.begona_usta.tasdiqlangan)

    def test_royxatdan_ommaviy_tasdiqlash(self):
        self.client.post('/admin/ustalar/usta/', {
            'action': 'tasdiqlash', '_selected_action': [self.begona_usta.pk],
        })
        self.begona_usta.refresh_from_db()
        self.assertTrue(self.begona_usta.tasdiqlangan)


# --- Xavfsizlik: cheklovlar, so'rov hajmi, katta rasmlar ---

LOGIN = '/api/v1/auth/login/'


class LoginCheklovTest(APITestCase):
    """Login cheklovini soxta X-Forwarded-For yoki IP almashtirish bilan chetlab o'tib bo'lmaydi."""

    def setUp(self):
        cache.clear()

    def urin(self, telefon='+998901234567', **sarlavhalar):
        return self.client.post(LOGIN, {'telefon': telefon, 'password': 'notogri'}, format='json',
                                **sarlavhalar).status_code

    def test_soxta_x_forwarded_for_cheklovni_chetlab_otmaydi(self):
        javoblar = [self.urin(HTTP_X_FORWARDED_FOR=f'10.0.0.{i}, 203.0.113.7') for i in range(6)]
        self.assertEqual(javoblar[:5], [401] * 5)
        self.assertEqual(javoblar[5], 429)

    @override_settings(KLIENT_IP_SARLAVHALARI=['True-Client-IP'])
    def test_cloudflare_sarlavhasi_boyicha_har_mijoz_alohida(self):
        for _ in range(5):
            self.urin(HTTP_TRUE_CLIENT_IP='198.51.100.1')
        self.assertEqual(self.urin(HTTP_TRUE_CLIENT_IP='198.51.100.1'), 429)
        # Boshqa mijoz (boshqa raqam bilan) bloklanmaydi
        self.assertEqual(self.urin('+998907654321', HTTP_TRUE_CLIENT_IP='198.51.100.2'), 401)

    @override_settings(KLIENT_IP_SARLAVHALARI=['True-Client-IP'])
    def test_notogri_sarlavha_qiymati_etiborga_olinmaydi(self):
        javoblar = [self.urin(HTTP_TRUE_CLIENT_IP=f'soxta-{i}') for i in range(6)]
        self.assertEqual(javoblar[5], 429)  # REMOTE_ADDR bo'yicha hisoblandi

    @override_settings(KLIENT_IP_SARLAVHALARI=['True-Client-IP'])
    def test_bitta_raqamga_turli_iplardan_urinish_cheklangan(self):
        javoblar = [self.urin(HTTP_TRUE_CLIENT_IP=f'198.51.100.{i}') for i in range(11)]
        self.assertEqual(javoblar[:10], [401] * 10)
        self.assertEqual(javoblar[10], 429)

    def test_telefon_yozilishi_farq_qilsa_ham_bitta_hisob(self):
        cache.clear()
        with override_settings(KLIENT_IP_SARLAVHALARI=['True-Client-IP']):
            for i in range(10):
                yozuv = '+998 90 123-45-67' if i % 2 else '998901234567'
                self.urin(yozuv, HTTP_TRUE_CLIENT_IP=f'198.51.100.{i}')
            self.assertEqual(self.urin('+998901234567', HTTP_TRUE_CLIENT_IP='198.51.100.99'), 429)


class AdminKirishCheklovTest(TestCase):
    def setUp(self):
        cache.clear()

    @override_settings(ADMIN_KIRISH_CHEKLOVI=(3, 900))
    def test_admin_login_cheklangan(self):
        javoblar = [
            self.client.post('/admin/login/', {'username': '+998901234567', 'password': 'x'},
                             HTTP_X_FORWARDED_FOR=f'10.0.0.{i}').status_code
            for i in range(4)
        ]
        self.assertEqual(javoblar[:3], [200, 200, 200])  # login formasi xato bilan qayta ochiladi
        self.assertEqual(javoblar[3], 429)

    @override_settings(ADMIN_KIRISH_CHEKLOVI=(3, 900))
    def test_api_auth_login_ham_cheklangan(self):
        for _ in range(3):
            self.client.post('/api-auth/login/', {'username': 'a', 'password': 'x'})
        self.assertEqual(self.client.post('/api-auth/login/', {'username': 'a', 'password': 'x'}).status_code, 429)

    @override_settings(ADMIN_KIRISH_CHEKLOVI=(3, 900))
    def test_get_sorov_cheklanmaydi(self):
        for _ in range(5):
            self.assertEqual(self.client.get('/admin/login/').status_code, 200)


class SorovHajmiTest(TestCase):
    @override_settings(SOROV_HAJMI_MB=1)
    def test_juda_katta_sorov_oqilmasdan_rad_etiladi(self):
        javob = self.client.post('/api/v1/arizalar/', data=b'x', content_type='application/octet-stream',
                                 CONTENT_LENGTH=str(2 * 1024 * 1024))
        self.assertEqual(javob.status_code, 413)
        self.assertEqual(javob.json()['code'], 'sorov_katta')


class KattaRasmTest(TestCase):
    """Fayl hajmi kichik, lekin piksellari juda ko'p rasm xotirani to'ldirib serverni to'xtatmasligi kerak."""

    def png(self, eni, boyi):
        import io

        from PIL import Image

        bufer = io.BytesIO()
        Image.new('L', (eni, boyi), 255).save(bufer, 'PNG')
        bufer.seek(0)
        return bufer

    @override_settings(RASM_MAX_PIKSEL=1_000_000)
    def test_piksel_chegarasidan_katta_rasm_rad_etiladi(self):
        from apps.core.exceptions import BiznesXatosi
        from apps.core.rasmlar import saqlashga_tayyorla

        with self.assertRaises(BiznesXatosi) as xato:
            saqlashga_tayyorla(self.png(1001, 1000))
        self.assertEqual(xato.exception.code, 'rasm_katta')
        saqlashga_tayyorla(self.png(1000, 1000))  # chegarada — qabul qilinadi

    def test_haqiqiy_hujum_rasmi_xotirani_toldirmaydi(self):
        import resource

        from apps.core.exceptions import BiznesXatosi
        from apps.core.rasmlar import saqlashga_tayyorla

        oldin = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        with self.assertRaises(BiznesXatosi):
            saqlashga_tayyorla(self.png(12000, 12000))  # ~150 KB fayl, ochilsa ~1.3 GB
        osish_mb = (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss - oldin) / 1024
        self.assertLess(osish_mb, 200)
