"""UstaAPI: login, token yangilash va xatolar. Haqiqiy server yo'q: httpx.MockTransport."""
import asyncio
import json

import httpx

from mcp_server.client import APIXatosi, UstaAPI
from mcp_server.sozlamalar import Sozlamalar

SOZLAMA = Sozlamalar(api_url='http://test', telefon='+998901112233', parol='maxfiy-parol')


class SoxtaServer:
    """Login/refresh va bitta himoyalangan endpoint'ni taqlid qiladi, kelgan so'rovlarni yozib boradi."""

    def __init__(self):
        self.sorovlar = []
        self.login_soni = 0
        self.yaroqli_access = None
        self.refresh_ishlaydi = True

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.sorovlar.append(request)
        yol = request.url.path
        if yol == '/api/v1/auth/login/':
            self.login_soni += 1
            self.yaroqli_access = f'access-{self.login_soni}'
            return httpx.Response(200, json={'access': self.yaroqli_access, 'refresh': f'refresh-{self.login_soni}'})
        if yol == '/api/v1/auth/refresh/':
            if not self.refresh_ishlaydi:
                return httpx.Response(401, json={'detail': 'Token is blacklisted'})
            eski = json.loads(request.content)['refresh']
            self.yaroqli_access = f'access-r-{eski}'
            return httpx.Response(200, json={'access': self.yaroqli_access, 'refresh': f'{eski}-yangi'})
        if yol == '/api/v1/arizalar/':
            if request.headers.get('Authorization') != f'Bearer {self.yaroqli_access}':
                return httpx.Response(401, json={'detail': 'Given token not valid', 'code': 'token_not_valid'})
            return httpx.Response(200, json={'count': 0, 'next': None, 'results': []})
        return httpx.Response(404, json={'detail': 'Not found.'})


def api_yarat(server, sozlama=SOZLAMA):
    return UstaAPI(sozlama, httpx.AsyncClient(transport=httpx.MockTransport(server), base_url='http://test'))


def ishla(coro):
    return asyncio.run(coro)


def test_login_bir_marta_token_qayta_ishlatiladi():
    server = SoxtaServer()
    api = api_yarat(server)

    async def ikki_marta():
        await api.sorov('GET', '/arizalar/')
        await api.sorov('GET', '/arizalar/')

    ishla(ikki_marta())
    assert server.login_soni == 1


def test_parallel_sorovlar_bitta_login_qiladi():
    server = SoxtaServer()
    api = api_yarat(server)

    async def parallel():
        await asyncio.gather(*(api.sorov('GET', '/arizalar/') for _ in range(5)))

    ishla(parallel())
    assert server.login_soni == 1


def test_muddati_tugagan_token_refresh_bilan_yangilanadi_va_yangi_refresh_saqlanadi():
    server = SoxtaServer()
    api = api_yarat(server)

    async def senariy():
        await api.sorov('GET', '/arizalar/')
        server.yaroqli_access = 'boshqa'  # access muddati tugadi
        await api.sorov('GET', '/arizalar/')

    ishla(senariy())
    assert server.login_soni == 1
    assert api._refresh == 'refresh-1-yangi'  # aylanuvchi refresh: eskisi qora ro'yxatda


def test_refresh_ishlamasa_qayta_login():
    server = SoxtaServer()
    api = api_yarat(server)

    async def senariy():
        await api.sorov('GET', '/arizalar/')
        server.yaroqli_access = 'boshqa'
        server.refresh_ishlaydi = False
        return await api.sorov('GET', '/arizalar/')

    assert ishla(senariy())['count'] == 0
    assert server.login_soni == 2


def test_parol_notogri_tushunarli_xato_va_sir_chiqmaydi():
    def server(request):
        return httpx.Response(401, json={'detail': 'No active account found with the given credentials'})

    try:
        ishla(api_yarat(server).sorov('GET', '/arizalar/'))
    except APIXatosi as e:
        assert 'USTA_PAROL' in e.message
        assert SOZLAMA.parol not in e.message
    else:
        raise AssertionError('APIXatosi kutilgan edi')


def test_kirish_malumotisiz_shaxsiy_sorov_yuborilmaydi():
    server = SoxtaServer()
    try:
        ishla(api_yarat(server, Sozlamalar(api_url='http://test')).sorov('GET', '/arizalar/'))
    except APIXatosi as e:
        assert 'USTA_TELEFON' in e.message
    assert server.sorovlar == []


def test_cheklov_va_maydon_xatolari():
    def server(request):
        if request.url.path.endswith('/cheklov/'):
            return httpx.Response(429, headers={'Retry-After': '42'}, json={'detail': 'Throttled.'})
        return httpx.Response(400, json={'manzil': ["Bu maydon bo'sh bo'lishi mumkin emas."]})

    api = api_yarat(server)
    for yol, kutilgan in (('/cheklov/', '42 soniyadan'), ('/maydon/', "manzil: Bu maydon")):
        try:
            ishla(api.ommaviy(yol))
        except APIXatosi as e:
            assert kutilgan in e.message
        else:
            raise AssertionError(yol)


def test_server_ochiq_bolmasa_yiqilmaydi():
    def server(request):
        raise httpx.ConnectError('ulanib bo\'lmadi')

    try:
        ishla(api_yarat(server).ommaviy('/kategoriyalar/'))
    except APIXatosi as e:
        assert 'ulanib' in e.message
