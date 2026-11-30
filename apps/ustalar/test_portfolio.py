"""Usta portfoliosi: ishlar, rasmlar (EXIF tozalash), arizaga bog'lash, katalog va ishonch ko'rsatkichlari."""
import io
from datetime import timedelta
from decimal import Decimal

from django.core.files.storage import default_storage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image

from apps.arizalar.models import Ariza, ArizaTarixi
from apps.core.testing import BaseAPITestCase, ariza_yarat, usta_yarat

from .models import Ish, IshRasm
from .services import javob_vaqti_daqiqa

ISHLARIM = '/api/v1/ishlarim/'
USTALAR = '/api/v1/ustalar/'


def rasm(nomi='ish.jpg', hajm=(1200, 900), exif_gps=False, rejim='RGB', format_='JPEG'):
    buf = io.BytesIO()
    img = Image.new(rejim, hajm, (120, 140, 160) if rejim == 'RGB' else (120, 140, 160, 0))
    if exif_gps:
        exif = Image.Exif()
        exif[0x0110] = 'Telefon modeli'  # Model
        exif[0x8825] = {1: 'N', 2: (41.0, 18.0, 0.0)}  # GPSInfo
        img.save(buf, format=format_, exif=exif)
    else:
        img.save(buf, format=format_)
    turi = 'image/png' if format_ == 'PNG' else 'image/jpeg'
    return SimpleUploadedFile(nomi, buf.getvalue(), content_type=turi)


class PortfolioYaratishTest(BaseAPITestCase):
    def setUp(self):
        super().setUp()
        self.kirish(self.usta.user)

    def yarat(self, rasmlar=None, **maydonlar):
        data = {'kategoriya_id': self.santexnik.pk, 'sarlavha': 'Hammomda quvur almashtirish', **maydonlar}
        data['rasmlar'] = rasmlar if rasmlar is not None else [rasm()]
        return self.client.post(ISHLARIM, data, format='multipart')

    def test_ish_rasmlar_bilan_yaratiladi(self):
        javob = self.yarat(rasmlar=[rasm(), rasm('b.jpg')])
        self.assertEqual(javob.status_code, 201, javob.data)
        self.assertEqual(len(javob.data['rasmlar']), 2)
        self.assertFalse(javob.data['tasdiqlangan'])
        self.assertTrue(javob.data['rasmlar'][0]['kichik'].endswith('_k.jpg'))

    def test_rasmsiz_ish_yaratilmaydi(self):
        javob = self.yarat(rasmlar=[])
        self.assertEqual(javob.status_code, 400)
        self.assertFalse(Ish.objects.exists())

    def test_oz_xizmati_bolmagan_ish_turi(self):
        javob = self.yarat(kategoriya_id=self.elektrik.pk)
        self.assertEqual(javob.status_code, 400)
        self.assertIn('kategoriya_id', javob.data)

    def test_mijoz_portfolio_yarata_olmaydi(self):
        self.kirish(self.mijoz)
        self.assertEqual(self.yarat().status_code, 403)

    def test_rasm_kichraytiriladi_va_exif_ochiriladi(self):
        self.assertEqual(self.yarat(rasmlar=[rasm(hajm=(4000, 3000), exif_gps=True)]).status_code, 201)
        ish_rasmi = IshRasm.objects.get()
        with default_storage.open(ish_rasmi.rasm.name) as f:
            katta = Image.open(f)
            self.assertLessEqual(max(katta.size), 1600)
            self.assertEqual(len(katta.getexif()), 0)  # GPS va telefon modeli qolmagan
        with default_storage.open(ish_rasmi.kichik.name) as f:
            self.assertEqual(Image.open(f).size, (640, 480))

    def test_shaffof_png_jpeg_ga_aylanadi(self):
        javob = self.yarat(rasmlar=[rasm('a.png', rejim='RGBA', format_='PNG')])
        self.assertEqual(javob.status_code, 201, javob.data)
        self.assertTrue(IshRasm.objects.get().rasm.name.endswith('.jpg'))

    @override_settings(PORTFOLIO_ISH_SONI=1)
    def test_ishlar_soni_cheklangan(self):
        self.assertEqual(self.yarat().status_code, 201)
        javob = self.yarat()
        self.assertEqual(javob.status_code, 400)
        self.assertEqual(javob.data['code'], 'ish_chegarasi')

    def test_yangi_ish_birinchi_chiqadi(self):
        birinchi = self.yarat(sarlavha='Birinchi').data['id']
        ikkinchi = self.yarat(sarlavha='Ikkinchi').data['id']
        idlar = [i['id'] for i in self.client.get(ISHLARIM).data]
        self.assertEqual(idlar, [ikkinchi, birinchi])


class PortfolioArizaBoglashTest(BaseAPITestCase):
    def setUp(self):
        super().setUp()
        self.kirish(self.usta.user)
        self.ariza = ariza_yarat(mijoz=self.mijoz, usta=self.usta, kategoriya=self.santexnik,
                                 status=Ariza.Status.BAJARILDI)
        Ariza.objects.filter(pk=self.ariza.pk).update(kelishilgan_narx=Decimal(250000))

    def yarat(self, ariza_id, **maydonlar):
        data = {'sarlavha': 'Kran', 'ariza_id': ariza_id, 'rasmlar': [rasm()], **maydonlar}
        return self.client.post(ISHLARIM, data, format='multipart')

    def test_bajarilgan_arizaga_boglanadi(self):
        javob = self.yarat(self.ariza.pk)
        self.assertEqual(javob.status_code, 201, javob.data)
        self.assertTrue(javob.data['tasdiqlangan'])
        self.assertEqual(javob.data['kategoriya']['id'], self.santexnik.pk)  # ish turi arizadan olinadi
        self.assertEqual(Decimal(javob.data['narx']), Decimal(250000))  # narx — kelishilgan narx

    def test_bajarilmagan_yoki_begona_ariza_bog_lanmaydi(self):
        yangi = ariza_yarat(mijoz=self.mijoz, usta=self.usta, kategoriya=self.santexnik)
        begona = ariza_yarat(mijoz=self.mijoz, usta=self.begona_usta, kategoriya=self.santexnik,
                             status=Ariza.Status.BAJARILDI)
        for ariza in (yangi, begona):
            javob = self.yarat(ariza.pk)
            self.assertEqual(javob.status_code, 400)
            self.assertIn('ariza_id', javob.data)

    def test_bitta_ariza_ikki_ishga_boglanmaydi(self):
        self.assertEqual(self.yarat(self.ariza.pk).status_code, 201)
        self.assertEqual(self.yarat(self.ariza.pk).status_code, 400)

    def test_boglash_mumkin_arizalar_royxati(self):
        javob = self.client.get(f'{ISHLARIM}arizalar/')
        self.assertEqual([a['id'] for a in javob.data], [self.ariza.pk])
        self.yarat(self.ariza.pk)
        self.assertEqual(self.client.get(f'{ISHLARIM}arizalar/').data, [])


class PortfolioBoshqarishTest(BaseAPITestCase):
    def setUp(self):
        super().setUp()
        self.kirish(self.usta.user)
        javob = self.client.post(ISHLARIM, {'kategoriya_id': self.santexnik.pk, 'sarlavha': 'Ish',
                                            'rasmlar': [rasm(), rasm('b.jpg')]}, format='multipart')
        self.ish_id = javob.data['id']
        self.url = f'{ISHLARIM}{self.ish_id}/'

    def test_tahrirlash(self):
        javob = self.client.patch(self.url, {'sarlavha': 'Yangi nom', 'narx': 90000}, format='json')
        self.assertEqual(javob.status_code, 200, javob.data)
        self.assertEqual(javob.data['sarlavha'], 'Yangi nom')

    def test_rasm_qoshish_va_ochirish(self):
        javob = self.client.post(f'{self.url}rasmlar/', {'rasmlar': [rasm()]}, format='multipart')
        self.assertEqual(len(javob.data['rasmlar']), 3)
        rasm_id = javob.data['rasmlar'][0]['id']
        fayl = IshRasm.objects.get(pk=rasm_id).rasm.name
        with self.captureOnCommitCallbacks(execute=True):
            javob = self.client.delete(f'{self.url}rasmlar/{rasm_id}/')
        self.assertEqual(len(javob.data['rasmlar']), 2)
        self.assertFalse(default_storage.exists(fayl))  # fayl diskda qolib ketmaydi

    def test_oxirgi_rasm_ochirilmaydi(self):
        rasmlar = list(IshRasm.objects.values_list('pk', flat=True))
        self.client.delete(f'{self.url}rasmlar/{rasmlar[0]}/')
        javob = self.client.delete(f'{self.url}rasmlar/{rasmlar[1]}/')
        self.assertEqual(javob.status_code, 400)
        self.assertEqual(javob.data['code'], 'oxirgi_rasm')

    @override_settings(PORTFOLIO_RASM_SONI=3)
    def test_rasmlar_soni_cheklangan(self):
        javob = self.client.post(f'{self.url}rasmlar/', {'rasmlar': [rasm(), rasm('c.jpg')]}, format='multipart')
        self.assertEqual(javob.status_code, 400)
        self.assertEqual(javob.data['code'], 'rasm_chegarasi')

    def test_begona_usta_ishiga_tegolmaydi(self):
        self.kirish(self.begona_usta.user)
        self.assertEqual(self.client.patch(self.url, {'sarlavha': 'x'}, format='json').status_code, 404)
        self.assertEqual(self.client.delete(self.url).status_code, 404)

    def test_tartiblash(self):
        ikkinchi = self.client.post(ISHLARIM, {'kategoriya_id': self.santexnik.pk, 'sarlavha': 'Ikki',
                                               'rasmlar': [rasm()]}, format='multipart').data['id']
        javob = self.client.post(f'{ISHLARIM}tartib/', {'idlar': [self.ish_id, ikkinchi]}, format='json')
        self.assertEqual([i['id'] for i in javob.data], [self.ish_id, ikkinchi])
        notogri = self.client.post(f'{ISHLARIM}tartib/', {'idlar': [self.ish_id]}, format='json')
        self.assertEqual(notogri.status_code, 400)

    def test_ish_ochirilsa_fayllar_ham_ochadi(self):
        fayllar = [r.rasm.name for r in IshRasm.objects.all()]
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.client.delete(self.url).status_code, 204)
        self.assertFalse(any(default_storage.exists(f) for f in fayllar))


class PortfolioKorinishTest(BaseAPITestCase):
    """Mijoz tomoni: usta sahifasi, katalog, filtr va yashirilgan ishlar."""

    def setUp(self):
        super().setUp()
        self.kirish(self.usta.user)
        for nom in ('Birinchi', 'Ikkinchi'):
            self.client.post(ISHLARIM, {'kategoriya_id': self.santexnik.pk, 'sarlavha': nom,
                                        'rasmlar': [rasm()]}, format='multipart')
        self.client.force_authenticate(None)

    def test_usta_sahifasida_ishlar(self):
        javob = self.client.get(f'{USTALAR}{self.usta.pk}/ishlar/')
        self.assertEqual(javob.status_code, 200)
        self.assertEqual([i['sarlavha'] for i in javob.data], ['Ikkinchi', 'Birinchi'])
        self.assertEqual(self.client.get(f'{USTALAR}{self.usta.pk}/').data['ishlar_soni'], 2)

    def test_yashirilgan_ish_korinmaydi(self):
        Ish.objects.filter(sarlavha='Birinchi').update(yashirilgan=True)
        self.assertEqual(len(self.client.get(f'{USTALAR}{self.usta.pk}/ishlar/').data), 1)
        self.assertEqual(self.client.get(f'{USTALAR}{self.usta.pk}/').data['ishlar_soni'], 1)

    def test_katalogda_muqovalar_va_filtr(self):
        javob = self.client.get(USTALAR, {'ishlar_bor': 'true'})
        self.assertEqual(javob.data['count'], 1)
        usta = javob.data['results'][0]
        self.assertEqual(usta['ishlar_soni'], 2)
        self.assertEqual(len(usta['muqovalar']), 2)
        self.assertEqual(self.client.get(USTALAR).data['count'], 2)  # filtrsiz: portfoliosiz usta ham chiqadi

    def test_katalog_sorovlar_soni_ishlar_soniga_bogliq_emas(self):
        for i in range(5):
            usta = usta_yarat(f'+99890200{i:04d}', shahar=self.shahar, kategoriyalar=[self.santexnik])
            ish = Ish.objects.create(usta=usta, kategoriya=self.santexnik, sarlavha='x')
            IshRasm.objects.create(ish=ish, rasm='portfolio/a.jpg', kichik='portfolio/a_k.jpg')
        # COUNT + ustalar + kategoriyalar + ishlar + rasmlar
        with self.assertNumQueries(5):
            self.client.get(USTALAR)


class IshonchKorsatkichlariTest(BaseAPITestCase):
    def taklif_bilan_ariza(self, daqiqa):
        ariza = ariza_yarat(mijoz=self.mijoz, usta=self.usta, kategoriya=self.santexnik)
        ArizaTarixi.objects.create(ariza=ariza, eski_status='yangi', yangi_status='narx_taklif',
                                   vaqt=ariza.yaratilgan + timedelta(minutes=daqiqa))
        return ariza

    def test_javob_vaqti_mediana(self):
        for daqiqa in (30, 50, 4000):  # bitta kechikkan javob natijani buzmaydi
            self.taklif_bilan_ariza(daqiqa)
        self.assertEqual(javob_vaqti_daqiqa(self.usta), 50)

    def test_malumot_kam_bolsa_korsatilmaydi(self):
        self.taklif_bilan_ariza(10)
        self.taklif_bilan_ariza(20)
        self.assertIsNone(javob_vaqti_daqiqa(self.usta))
        self.assertIsNone(self.client.get(f'{USTALAR}{self.usta.pk}/').data['javob_vaqti'])

    def test_faqat_birinchi_taklif_hisoblanadi(self):
        for daqiqa in (10, 20, 30):
            ariza = self.taklif_bilan_ariza(daqiqa)
            # Narx rad etilib, keyin qayta taklif qilingan: bu ikkinchi taklif javob tezligiga kirmaydi
            ArizaTarixi.objects.create(ariza=ariza, eski_status='yangi', yangi_status='narx_taklif',
                                       vaqt=ariza.yaratilgan + timedelta(days=3))
        self.assertEqual(javob_vaqti_daqiqa(self.usta), 20)

    def test_bajarilgan_ishlar_soni(self):
        for status in (Ariza.Status.BAJARILDI, Ariza.Status.BAJARILDI, Ariza.Status.BEKOR):
            ariza_yarat(mijoz=self.mijoz, usta=self.usta, kategoriya=self.santexnik, status=status)
        javob = self.client.get(f'{USTALAR}{self.usta.pk}/')
        self.assertEqual(javob.data['bajarilgan_soni'], 2)
        katalogda = next(u for u in self.client.get(USTALAR).data['results'] if u['id'] == self.usta.pk)
        self.assertEqual(katalogda['bajarilgan_soni'], 2)


class UstaTelefonMaxfiyTest(BaseAPITestCase):
    """Usta sahifasi hammaga ochiq: telefon raqamlarini u orqali yig'ib bo'lmasligi kerak."""

    def test_telefon_ochiq_apida_yoq(self):
        for kim in (None, self.mijoz):
            self.client.force_authenticate(kim)
            javob = self.client.get(f'{USTALAR}{self.usta.pk}/')
            self.assertNotIn('telefon', javob.data)
            self.assertFalse(javob.data['menikimi'])

    def test_usta_oz_profilini_taniydi(self):
        self.kirish(self.usta.user)
        self.assertTrue(self.client.get(f'{USTALAR}{self.usta.pk}/').data['menikimi'])
        self.assertTrue(self.client.get(f'{USTALAR}men/').data['menikimi'])

    def test_katta_rasm_portfolioga_yuklanmaydi(self):
        self.kirish(self.usta.user)
        with override_settings(RASM_MAX_PIKSEL=100_000):
            javob = self.client.post(ISHLARIM, {'kategoriya_id': self.santexnik.pk, 'sarlavha': 'x',
                                                'rasmlar': [rasm(hajm=(1000, 1000))]}, format='multipart')
        self.assertEqual(javob.status_code, 400)
        self.assertEqual(javob.data['code'], 'rasm_katta')
        self.assertFalse(Ish.objects.exists())
