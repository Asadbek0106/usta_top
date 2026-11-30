"""So'rovlar cheklovi (throttling): mijozning haqiqiy IP manzili va login uchun qo'shimcha himoya.

Muammo: DRF sukut bo'yicha IP'ni X-Forwarded-For sarlavhasidan oladi. Bu sarlavhani foydalanuvchi o'zi
yozib yuborishi mumkin, Render esa uni tozalamaydi — faqat oxiriga qo'shadi. Natijada har so'rovda boshqa
"soxta IP" yozib, login cheklovini butunlay chetlab o'tish mumkin edi (parolni cheksiz taxmin qilish).

Yechim:
1. X-Forwarded-For'ga umuman ishonilmaydi.
2. Production'da (Render) IP Cloudflare qo'yadigan sarlavhadan olinadi: Render doim Cloudflare ortida turadi,
   Cloudflare bu sarlavhani har so'rovda o'zi yozadi va mijoz uni almashtira olmaydi.
   Qaysi sarlavhalarga ishonish KLIENT_IP_SARLAVHALARI sozlamasida (prod.py) — boshqa joyda ular yo'q,
   chunki Cloudflare'siz ularni ham soxtalashtirish mumkin.
3. Login uchun IP'ga bog'liq bo'lmagan ikkinchi qatlam: bitta telefon raqamga soatiga cheklangan urinish.
   IP aniqlash biror sabab bilan ishlamay qolsa ham, bitta akkauntning parolini terib bo'lmaydi.
"""
import ipaddress
import re

from django.conf import settings
from rest_framework.throttling import AnonRateThrottle, ScopedRateThrottle, SimpleRateThrottle, UserRateThrottle


def klient_ip(request):
    """So'rov yuborgan mijozning IP manzili (soxtalashtirib bo'lmaydigan manbadan)."""
    meta = getattr(request, 'META', request)
    for sarlavha in settings.KLIENT_IP_SARLAVHALARI:
        qiymat = (meta.get('HTTP_' + sarlavha.upper().replace('-', '_')) or '').strip()
        try:
            return str(ipaddress.ip_address(qiymat))
        except ValueError:
            continue
    return meta.get('REMOTE_ADDR') or ''


class _HaqiqiyIp:
    def get_ident(self, request):
        return klient_ip(request)


class AnonCheklov(_HaqiqiyIp, AnonRateThrottle):
    pass


class FoydalanuvchiCheklov(_HaqiqiyIp, UserRateThrottle):
    pass


class SohaCheklov(_HaqiqiyIp, ScopedRateThrottle):
    pass


def telefon_kaliti(qiymat):
    """'+998 90 123-45-67' va '998901234567' bitta kalit bo'lsin: faqat raqamlar."""
    return re.sub(r'\D', '', str(qiymat or ''))[-12:]


class TelefonCheklov(SimpleRateThrottle):
    """Bitta telefon raqamga login urinishlari soni (qaysi IP'dan kelishidan qat'i nazar)."""

    scope = 'login_telefon'

    def get_cache_key(self, request, view):
        telefon = telefon_kaliti(request.data.get('telefon') if hasattr(request, 'data') else '')
        if not telefon:
            return None
        return self.cache_format % {'scope': self.scope, 'ident': telefon}
