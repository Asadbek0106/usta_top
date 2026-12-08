"""Bir vaqtdagi so'rovlar bilan tasdiqlash kodini tanlab topib bo'lmasligi (faqat PostgreSQL'da sinaladi)."""
import threading
import unittest

from django.conf import settings
from django.db import connection
from django.test import TransactionTestCase
from rest_framework.exceptions import ValidationError

from .models import TelefonTasdiq
from .serializers import tasdiq_kodini_tekshir

TELEFON = '+998901119999'


@unittest.skipUnless(connection.vendor == 'postgresql', "select_for_update faqat haqiqiy bazada ishlaydi")
class ParallelUrinishlarTest(TransactionTestCase):
    def test_parallel_sorovlar_urinishlar_chegarasidan_oshmaydi(self):
        TelefonTasdiq.objects.create(telefon=TELEFON, kod='123456', chat_id=1)
        natijalar = []
        boshlash = threading.Barrier(12)

        def urin(kod):
            boshlash.wait()  # hamma oqim bir vaqtda boshlaydi
            try:
                tasdiq_kodini_tekshir(TELEFON, kod, TelefonTasdiq.Maqsad.ROYXAT)
                natijalar.append('togri')
            except ValidationError as xato:
                natijalar.append(str(xato.detail['kod']))
            finally:
                connection.close()

        oqimlar = [threading.Thread(target=urin, args=(f'{i:06d}',)) for i in range(12)]
        for oqim in oqimlar:
            oqim.start()
        for oqim in oqimlar:
            oqim.join()

        # Har bir xato urinish navbat bilan sanaladi: kod tekshirilgan urinishlar soni chegaradan oshmaydi
        tekshirilgan = sum('noto\'g\'ri' in n for n in natijalar)
        self.assertEqual(tekshirilgan, settings.TASDIQ_KOD_URINISHLAR)
        self.assertEqual(TelefonTasdiq.objects.get().urinishlar, settings.TASDIQ_KOD_URINISHLAR)
