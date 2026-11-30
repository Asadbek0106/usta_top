"""Django darajasidagi himoya: DRF'dan tashqaridagi login sahifalari va juda katta so'rovlar."""
from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponse, JsonResponse

from .throttling import klient_ip, telefon_kaliti


class SorovHajmiCheklovi:
    """Juda katta so'rovni (masalan, 1 GB "rasm") o'qishdan oldin rad etadi.

    Rasm hajmi serializer'da ham tekshiriladi, lekin u fayl to'liq yuklanib bo'lgandan keyin ishlaydi:
    shu paytgacha server trafik va diskni sarflab bo'ladi. Content-Length sarlavhasi bo'yicha oldindan to'xtatiladi.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            hajm = int(request.META.get('CONTENT_LENGTH') or 0)
        except ValueError:
            hajm = 0
        chegara = settings.SOROV_HAJMI_MB * 1024 * 1024
        if hajm > chegara:
            return JsonResponse(
                {'detail': f"So'rov juda katta: ko'pi bilan {settings.SOROV_HAJMI_MB} MB.", 'code': 'sorov_katta'},
                status=413,
            )
        return self.get_response(request)


class KirishSahifalariCheklovi:
    """Admin panel (/admin/login/) va DRF login sahifasi (/api-auth/login/) uchun parol terishdan himoya.

    Django admin login'ida o'zida hech qanday cheklov yo'q. API login (/api/v1/auth/login/) DRF throttling bilan
    himoyalangan, bu ikki sahifa esa oddiy Django view — shuning uchun shu yerda cheklanadi:
    bitta IP'dan va bitta telefon raqamga muayyan vaqt ichida cheklangan urinish.
    """

    YOLLAR = ('/admin/login/', '/api-auth/login/')

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method == 'POST' and request.path in self.YOLLAR:
            soni, soniya = settings.ADMIN_KIRISH_CHEKLOVI
            kalitlar = [f'kirish-cheklov:ip:{klient_ip(request)}']
            telefon = telefon_kaliti(request.POST.get('username'))
            if telefon:
                kalitlar.append(f'kirish-cheklov:tel:{telefon}')
            for kalit in kalitlar:
                cache.add(kalit, 0, soniya)
                try:
                    urinish = cache.incr(kalit)
                except ValueError:  # kalit shu orada muddati tugab o'chib ketgan
                    cache.set(kalit, 1, soniya)
                    urinish = 1
                if urinish > soni:
                    return HttpResponse(
                        "Urinishlar juda ko'p. 15 daqiqadan keyin qaytadan urinib ko'ring.",
                        status=429, content_type='text/plain; charset=utf-8',
                    )
        return self.get_response(request)
