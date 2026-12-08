"""Celery Beat rejali vazifalari: eski kodlar va muddati o'tgan JWT tokenlarni tozalash."""
from datetime import timedelta

from django.conf import settings
from django.test import TestCase
from django.utils import timezone
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

from apps.core.testing import foydalanuvchi_yarat
from config.celery import app

from .models import TelefonTasdiq
from .tasks import eski_tasdiq_kodlarini_tozala, eskirgan_tokenlarni_tozala


class EskiKodlarniTozalashTest(TestCase):
    def kod(self, yoshi):
        tasdiq = TelefonTasdiq.objects.create(telefon='+998901112233', kod='123456', chat_id=1)
        # yaratilgan maydoni auto_now_add: vaqtni keyin update bilan o'zgartiramiz
        TelefonTasdiq.objects.filter(pk=tasdiq.pk).update(yaratilgan=timezone.now() - yoshi)
        return tasdiq

    def test_bir_kundan_eski_kodlar_ochiriladi(self):
        eski = self.kod(timedelta(days=2))
        yangi = self.kod(timedelta(minutes=5))
        self.assertEqual(eski_tasdiq_kodlarini_tozala.delay().get(), 1)
        self.assertFalse(TelefonTasdiq.objects.filter(pk=eski.pk).exists())
        self.assertTrue(TelefonTasdiq.objects.filter(pk=yangi.pk).exists())


class EskirganTokenlarniTozalashTest(TestCase):
    def test_muddati_otgan_tokenlar_ochiriladi(self):
        user = foydalanuvchi_yarat('+998901112244')
        hozir = timezone.now()
        OutstandingToken.objects.create(user=user, jti='eski', token='x', expires_at=hozir - timedelta(days=1))
        OutstandingToken.objects.create(user=user, jti='amalda', token='y', expires_at=hozir + timedelta(days=1))
        eskirgan_tokenlarni_tozala.delay()
        self.assertEqual(list(OutstandingToken.objects.values_list('jti', flat=True)), ['amalda'])


class BeatJadvaliTest(TestCase):
    def test_jadvaldagi_har_bir_vazifa_mavjud(self):
        # Vazifa nomida xato bo'lsa, beat uni har kuni jim o'tkazib yuborardi
        app.loader.import_default_modules()
        for nom, qator in settings.CELERY_BEAT_SCHEDULE.items():
            self.assertIn(qator['task'], app.tasks, nom)
