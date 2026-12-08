"""To'liq zanjir: MCP mijoz -> MCP server -> httpx -> haqiqiy Django API (test bazasi).

Tarmoq yo'q: httpx so'rovlari DRF test mijoziga uzatiladi. Shu tariqa ruxsatlar, status o'tishlari va
telefon qoidasi backend'ning o'zida tekshiriladi, soxta javoblarda emas.
"""
import json
from decimal import Decimal

import httpx
from asgiref.sync import async_to_sync, sync_to_async
from mcp import Client
from rest_framework.test import APIClient

from apps.arizalar.models import Ariza
from apps.core.testing import PAROL, BaseAPITestCase, ariza_yarat
from mcp_server.client import UstaAPI
from mcp_server.server import yarat
from mcp_server.sozlamalar import Sozlamalar


class DjangoTransport(httpx.AsyncBaseTransport):
    """httpx so'rovini Django'ning test mijoziga uzatadi (bitta oqimda, test tranzaksiyasi ichida)."""

    def __init__(self):
        self.mijoz = APIClient()

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        # thread_sensitive: test oqimining o'zida, o'sha baza ulanishi (test tranzaksiyasi) bilan bajariladi
        return await sync_to_async(self._bajar)(request)

    def _bajar(self, request: httpx.Request) -> httpx.Response:
        qoshimcha = {}
        if 'authorization' in request.headers:
            qoshimcha['HTTP_AUTHORIZATION'] = request.headers['authorization']
        yol = request.url.raw_path.decode()
        javob = self.mijoz.generic(
            request.method, yol, data=request.content, content_type='application/json', **qoshimcha,
        )
        return httpx.Response(javob.status_code, headers=dict(javob.headers.items()), content=javob.content)


class MCPIntegratsiyaTest(BaseAPITestCase):
    def chaqir(self, user, *chaqiruvlar):
        """user nomidan MCP server yaratib, (tool, argumentlar) ketma-ketligini bajaradi."""
        sozlama = Sozlamalar(api_url='http://testserver', telefon=user.telefon if user else '', parol=PAROL)
        api = UstaAPI(sozlama, httpx.AsyncClient(transport=DjangoTransport(), base_url='http://testserver'))

        async def ishga_tushir():
            natijalar = []
            async with Client(yarat(sozlama, api)) as mijoz:
                for nom, argumentlar in chaqiruvlar:
                    javob = await mijoz.call_tool(nom, argumentlar)
                    self.assertFalse(javob.is_error, javob.content)
                    natijalar.append(json.loads(javob.content[0].text))
            return natijalar

        return async_to_sync(ishga_tushir)()

    # ---------- ommaviy ----------

    def test_ommaviy_tool_lar_kirishsiz_ishlaydi(self):
        kategoriyalar, qidiruv = self.chaqir(
            None, ('kategoriyalar_royxati', {}), ('ustalarni_qidir', {'kategoriya': 'santexnik'}),
        )
        self.assertEqual({k['slug'] for k in kategoriyalar['kategoriyalar']}, {'santexnik', 'elektrik'})
        self.assertEqual(qidiruv['jami_topildi'], 2)
        self.assertNotIn(self.usta.user.telefon, json.dumps(qidiruv))

    # ---------- mijoz ----------

    def test_ariza_yaratish_va_narx_kelishilgach_telefon_ochiladi(self):
        (yaratildi,) = self.chaqir(self.mijoz, ('ariza_yaratish', {
            'usta_id': self.usta.pk, 'kategoriya': 'Santexnik', 'tavsif': 'Kran oqyapti', 'manzil': 'Chilonzor',
        }))
        ariza = Ariza.objects.get(pk=yaratildi['ariza']['id'])
        self.assertEqual((ariza.mijoz, ariza.usta, ariza.kategoriya), (self.mijoz, self.usta, self.santexnik))
        self.assertNotIn('telefon', yaratildi['ariza']['usta'])

        (taklif,) = self.chaqir(self.usta.user, ('narx_taklif_qilish', {'ariza_id': ariza.pk, 'narx': 150000}))
        self.assertEqual(taklif['ariza']['status'], 'narx_taklif')
        self.assertEqual(taklif['ariza']['taklif_narx_som'], 150000)

        eskirgan, rozi = self.chaqir(
            self.mijoz,
            ('narxga_rozilik', {'ariza_id': ariza.pk, 'kutilgan_narx': 100000}),
            ('narxga_rozilik', {'ariza_id': ariza.pk, 'kutilgan_narx': 150000}),
        )
        self.assertEqual(eskirgan['kod'], 'narx_ozgargan')
        self.assertEqual(rozi['ariza']['status'], 'qabul')
        self.assertEqual(rozi['ariza']['kelishilgan_narx_som'], 150000)
        self.assertEqual(rozi['ariza']['usta']['telefon'], self.usta.user.telefon)

    def test_begona_arizani_korib_ham_ozgartirib_ham_bolmaydi(self):
        ariza = ariza_yarat(mijoz=self.mijoz, usta=self.usta, kategoriya=self.santexnik)
        holat, bekor, royxat = self.chaqir(
            self.begona_mijoz,
            ('ariza_holati', {'ariza_id': ariza.pk}),
            ('arizani_bekor_qilish', {'ariza_id': ariza.pk}),
            ('mening_arizalarim', {}),
        )
        self.assertIn('xato', holat)
        self.assertIn('xato', bekor)
        self.assertEqual(royxat['jami'], 0)
        ariza.refresh_from_db()
        self.assertEqual(ariza.status, Ariza.Status.YANGI)

    def test_mijoz_ozi_narx_taklif_qila_olmaydi(self):
        ariza = ariza_yarat(mijoz=self.mijoz, usta=self.usta, kategoriya=self.santexnik)
        (natija,) = self.chaqir(self.mijoz, ('narx_taklif_qilish', {'ariza_id': ariza.pk, 'narx': 1}))
        self.assertIn('xato', natija)
        ariza.refresh_from_db()
        self.assertIsNone(ariza.taklif_narx)

    def test_kelishilmagan_arizada_telefon_chiqmaydi(self):
        ariza = ariza_yarat(mijoz=self.mijoz, usta=self.usta, kategoriya=self.santexnik)
        ariza.status, ariza.taklif_narx = Ariza.Status.NARX_TAKLIF, Decimal(150000)
        ariza.save()
        royxat, holat = self.chaqir(
            self.mijoz, ('mening_arizalarim', {'status': 'narx_taklif'}), ('ariza_holati', {'ariza_id': ariza.pk}),
        )
        self.assertEqual(royxat['jami'], 1)
        self.assertNotIn(self.usta.user.telefon, json.dumps(royxat) + json.dumps(holat))

    def test_notogri_parol(self):
        sozlama = Sozlamalar(api_url='http://testserver', telefon=self.mijoz.telefon, parol='notogri')
        api = UstaAPI(sozlama, httpx.AsyncClient(transport=DjangoTransport(), base_url='http://testserver'))

        async def ishga_tushir():
            async with Client(yarat(sozlama, api)) as mijoz:
                return json.loads((await mijoz.call_tool('mening_arizalarim', {})).content[0].text)

        natija = async_to_sync(ishga_tushir)()
        self.assertIn('USTA_PAROL', natija['xato'])
        self.assertNotIn('notogri', natija['xato'])
