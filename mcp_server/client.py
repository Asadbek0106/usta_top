"""Usta REST API uchun HTTP mijoz: JWT bilan kirish, token yangilash va xatolarni tushunarli matnga aylantirish.

Muhim cheklovlar (backend'dan):
- Login IP bo'yicha daqiqasiga 5 ta, bitta raqamga soatiga 10 ta urinish. Shuning uchun har chaqiruvda emas,
  faqat token yo'q yoki yaroqsiz bo'lganda login qilinadi.
- Access token 30 daqiqa yashaydi. Refresh token aylanadi (ROTATE_REFRESH_TOKENS) va eskisi qora ro'yxatga
  tushadi, shuning uchun refresh'dan keyin javobdagi YANGI refresh token saqlanadi.
- Tokenlar faqat jarayon xotirasida turadi: diskka, log'ga yoki tool natijasiga hech qachon chiqmaydi.
"""
import asyncio
import logging

import httpx

from .sozlamalar import Sozlamalar

logger = logging.getLogger(__name__)

API = '/api/v1'


class APIXatosi(Exception):
    """API so'rovi muvaffaqiyatsiz tugadi. message foydalanuvchiga ko'rsatsa bo'ladigan matn."""

    def __init__(self, message: str, *, status: int | None = None, code: str | None = None):
        super().__init__(message)
        self.message = message
        self.status = status
        self.code = code

    def dict(self) -> dict:
        natija = {'xato': self.message}
        if self.code:
            natija['kod'] = self.code
        return natija


def _xato_matni(javob: httpx.Response) -> tuple[str, str | None]:
    """DRF xato javobidan (detail yoki maydon xatolari) qisqa matn yasaydi."""
    try:
        data = javob.json()
    except ValueError:
        return f"Server xatosi ({javob.status_code})", None
    if isinstance(data, dict):
        if 'detail' in data:
            return str(data['detail']), data.get('code')
        qismlar = []
        for maydon, xatolar in data.items():
            matn = '; '.join(map(str, xatolar)) if isinstance(xatolar, list) else str(xatolar)
            qismlar.append(matn if maydon == 'non_field_errors' else f"{maydon}: {matn}")
        if qismlar:
            return ' | '.join(qismlar), None
    if isinstance(data, list) and data:
        return '; '.join(map(str, data)), None
    return f"Server xatosi ({javob.status_code})", None


_STATUS_MATNI = {
    401: "Kirish rad etildi: USTA_TELEFON yoki USTA_PAROL noto'g'ri.",
    403: "Bu amalga ruxsat yo'q.",
    404: "Topilmadi (yoki bu ariza sizga tegishli emas).",
}


class UstaAPI:
    def __init__(self, sozlama: Sozlamalar, http: httpx.AsyncClient | None = None):
        self.sozlama = sozlama
        self.http = http or httpx.AsyncClient(base_url=sozlama.api_url, timeout=sozlama.timeout)
        self._access: str | None = None
        self._refresh: str | None = None
        self._qulf = asyncio.Lock()

    async def yop(self) -> None:
        await self.http.aclose()

    # ---------- past daraja ----------

    async def _yubor(self, method: str, yol: str, *, token: str | None = None, **kwargs) -> httpx.Response:
        sarlavha = {'Accept': 'application/json'}
        if token:
            sarlavha['Authorization'] = f'Bearer {token}'
        try:
            return await self.http.request(method, API + yol, headers=sarlavha, **kwargs)
        except httpx.TimeoutException as e:
            raise APIXatosi("Server javob bermadi (timeout). Birozdan keyin qayta urinib ko'ring.") from e
        except httpx.HTTPError as e:
            raise APIXatosi(f"Serverga ulanib bo'lmadi: {self.sozlama.api_url}") from e

    def _tekshir(self, javob: httpx.Response):
        if javob.is_success:
            return javob.json() if javob.content else {}
        if javob.status_code == 429:
            kutish = javob.headers.get('Retry-After')
            matn = "So'rovlar cheklovidan oshdi."
            if kutish:
                matn += f" {kutish} soniyadan keyin qayta urinib ko'ring."
            raise APIXatosi(matn, status=429, code='cheklov')
        matn, kod = _xato_matni(javob)
        if javob.status_code in (401, 404):
            matn = _STATUS_MATNI[javob.status_code]  # server matni (masalan, token tafsiloti) kerak emas
        elif javob.status_code == 403 and not matn:
            matn = _STATUS_MATNI[403]
        raise APIXatosi(matn, status=javob.status_code, code=kod)

    # ---------- autentifikatsiya ----------

    async def _login(self) -> None:
        if not self.sozlama.kirish_bor:
            raise APIXatosi("Bu amal uchun kirish kerak: USTA_TELEFON va USTA_PAROL berilmagan.")
        javob = await self._yubor(
            'POST', '/auth/login/', json={'telefon': self.sozlama.telefon, 'password': self.sozlama.parol},
        )
        data = self._tekshir(javob)
        self._access, self._refresh = data['access'], data['refresh']
        logger.info("Usta API'ga kirildi")

    async def _yangila(self) -> bool:
        """Refresh token bilan yangi access oladi. Muvaffaqiyatsiz bo'lsa False (unda qayta login)."""
        if not self._refresh:
            return False
        javob = await self._yubor('POST', '/auth/refresh/', json={'refresh': self._refresh})
        if not javob.is_success:
            self._access = self._refresh = None
            return False
        data = javob.json()
        self._access = data['access']
        self._refresh = data.get('refresh', self._refresh)  # aylanuvchi refresh: yangisini saqlaymiz
        return True

    async def _token(self, eskisi: str | None = None) -> str:
        """Yaroqli access token. eskisi berilsa, u rad etilgan: yangilanadi (bir nechta parallel so'rov bitta
        login/refresh bilan kifoyalanadi)."""
        async with self._qulf:
            if self._access and self._access != eskisi:
                return self._access
            if not (eskisi and await self._yangila()):
                await self._login()
            return self._access

    # ---------- yuqori daraja ----------

    async def ommaviy(self, yol: str, params: dict | None = None):
        """Kirishsiz GET (kategoriyalar, qidiruv va h.k.)."""
        params = {k: v for k, v in (params or {}).items() if v not in (None, '')}
        return self._tekshir(await self._yubor('GET', yol, params=params))

    async def sorov(self, method: str, yol: str, *, json: dict | None = None, params: dict | None = None):
        """Foydalanuvchi nomidan so'rov. 401 bo'lsa token bir marta yangilanib, so'rov takrorlanadi."""
        if params:
            params = {k: v for k, v in params.items() if v not in (None, '')}
        token = await self._token()
        javob = await self._yubor(method, yol, token=token, json=json, params=params)
        if javob.status_code == 401:
            token = await self._token(eskisi=token)
            javob = await self._yubor(method, yol, token=token, json=json, params=params)
        return self._tekshir(javob)
