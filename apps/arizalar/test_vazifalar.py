"""Bildirishnomalarning Celery orqali yuborilishi: navbatga qo'yish, qayta urinish va zaxira (thread)."""
from decimal import Decimal
from unittest.mock import patch

from django.test import TestCase, override_settings
from kombu.exceptions import OperationalError

from apps.core.testing import BaseAPITestCase, ariza_yarat

from . import bildirishnomalar, services
from .tasks import TelegramVaqtinchalikXato, telegram_bildirishnoma


@override_settings(TELEGRAM_BOT_TOKEN='test-token', BILDIRISHNOMA_FONDA=True, CELERY_YOQILGAN=True)
class CeleryOrqaliYuborishTest(BaseAPITestCase):
    def setUp(self):
        super().setUp()
        self.mijoz.telegram_chat_id = 200
        self.mijoz.save(update_fields=['telegram_chat_id'])
        self.ariza = ariza_yarat(mijoz=self.mijoz, usta=self.usta, kategoriya=self.santexnik)

    def narx_taklif(self):
        with self.captureOnCommitCallbacks(execute=True):
            services.narx_taklif_qilish(self.ariza, narx=Decimal(150000), kim=self.usta.user)

    @patch('apps.core.fon.threading.Thread')
    @patch.object(telegram_bildirishnoma, 'apply_async')
    def test_xabar_celery_navbatiga_qoyiladi(self, apply_async, thread):
        self.narx_taklif()
        apply_async.assert_called_once()
        user_id, chat_id, matn, _ = apply_async.call_args.kwargs['args']
        self.assertEqual((user_id, chat_id), (self.mijoz.pk, 200))
        self.assertIn("150 000 so'm", matn)
        thread.assert_not_called()

    @patch('apps.core.fon.threading.Thread')
    @patch.object(telegram_bildirishnoma, 'apply_async', side_effect=OperationalError('Redis ishlamayapti'))
    def test_broker_ishlamasa_xabar_oqimda_yuboriladi(self, apply_async, thread):
        self.narx_taklif()
        thread.assert_called_once()
        self.assertEqual(thread.call_args.kwargs['args'][1], 200)

    @override_settings(CELERY_YOQILGAN=False)
    @patch('apps.core.fon.threading.Thread')
    @patch.object(telegram_bildirishnoma, 'apply_async')
    def test_celery_ochiq_bolsa_avvalgidek_oqimda(self, apply_async, thread):
        self.narx_taklif()
        apply_async.assert_not_called()
        thread.assert_called_once()

    @patch('apps.arizalar.bildirishnomalar.xabar_yubor', return_value={'ok': True})
    def test_vazifa_xabarni_haqiqatan_yuboradi(self, xabar_yubor):
        # CELERY_TASK_ALWAYS_EAGER: vazifa navbatsiz, shu joyning o'zida bajariladi
        self.narx_taklif()
        xabar_yubor.assert_called_once()
        self.assertEqual(xabar_yubor.call_args.args[0], 200)


@override_settings(TELEGRAM_BOT_TOKEN='test-token')
class TelegramJavobiniTekshirishTest(TestCase):
    """Qaysi xatoda qayta urinish kerak, qaysi birida — yo'q."""

    def natija(self, javob):
        with patch('apps.arizalar.bildirishnomalar.xabar_yubor', return_value=javob):
            return bildirishnomalar._yubor_va_tekshir(1, 200, 'Salom', None)

    def test_yuborildi(self):
        self.assertTrue(self.natija({'ok': True}))

    def test_vaqtinchalik_xatolarda_qayta_urinish_kerak(self):
        self.assertFalse(self.natija(None))  # tarmoq / timeout
        self.assertFalse(self.natija({'ok': False, 'error_code': 429, 'description': 'Too Many Requests'}))
        self.assertFalse(self.natija({'ok': False, 'error_code': 502, 'description': 'Bad Gateway'}))

    def test_doimiy_xatolarda_qayta_urinilmaydi(self):
        self.assertTrue(self.natija({'ok': False, 'error_code': 400, 'description': 'chat not found'}))
        self.assertTrue(self.natija({'ok': False, 'error_code': 403, 'description': 'bot was blocked'}))

    def test_vaqtinchalik_xatoda_vazifa_qayta_urinadi(self):
        self.assertIn(TelegramVaqtinchalikXato, telegram_bildirishnoma.autoretry_for)
        with patch('apps.arizalar.bildirishnomalar.xabar_yubor', return_value=None), \
                patch.object(telegram_bildirishnoma, 'retry', side_effect=TelegramVaqtinchalikXato) as retry:
            with self.assertRaises(TelegramVaqtinchalikXato):
                telegram_bildirishnoma.apply(args=(1, 200, 'Salom', None), throw=True)
        retry.assert_called_once()


@override_settings(BILDIRISHNOMA_FONDA=True, CELERY_YOQILGAN=True, ANTHROPIC_API_KEY='test-kalit')
class AiJavobCeleryTest(TestCase):
    """AI javoblari ham Celery orqali, alohida "ai" navbatida tayyorlanadi."""

    @patch('apps.core.fon.threading.Thread')
    def test_ai_javob_navbatga_qoyiladi(self, thread):
        from apps.yordamchi import services
        from apps.yordamchi.tasks import ai_javob

        with patch.object(ai_javob, 'apply_async') as apply_async:
            services.javob_yubor(300, 'Santexnik kerak')
        self.assertEqual(apply_async.call_args.kwargs['args'], (300, 'Santexnik kerak'))
        thread.assert_not_called()

    def test_ai_vazifasi_alohida_navbatda(self):
        from django.conf import settings

        self.assertEqual(settings.CELERY_TASK_ROUTES['apps.yordamchi.tasks.*'], {'queue': 'ai'})

    @patch('apps.yordamchi.services._javob_tayyorla_va_yubor')
    def test_vazifa_javobni_tayyorlaydi(self, tayyorla):
        from apps.yordamchi.tasks import ai_javob

        ai_javob.delay(300, 'Salom')  # CELERY_TASK_ALWAYS_EAGER
        tayyorla.assert_called_once_with(300, 'Salom')
