"""API javobini model uchun ixcham va xavfsiz ko'rinishga keltirish.

Biznes qoidasi: telefon raqam (usta ham, mijoz ham) faqat narx kelishilgandan keyin ochiladi.
Backend bu qoidani o'zi ham bajarishi kerak, lekin MCP qatlami unga suyanmaydi: API qaytarsa ham,
ariza "qabul" yoki "bajarildi" holatiga yetmaguncha raqam natijaga kirmaydi.
"""
import re
from decimal import Decimal, InvalidOperation

ALOQA_OCHIQ = frozenset({'qabul', 'bajarildi'})

# +998 90 123 45 67, 901234567, 90-123-45-67 kabi ketma-ket 7+ raqamli yozuvlar (asboblar.py dagi bilan bir xil)
_TELEFON = re.compile(r'\+?\d[\d\s\-().]{6,}\d')


def yashir(matn) -> str:
    return _TELEFON.sub('[yashirilgan]', str(matn or ''))


def som(qiymat) -> int | None:
    """API'dagi "150000.00" kabi narxni butun so'mga aylantiradi."""
    if qiymat in (None, ''):
        return None
    try:
        return int(Decimal(str(qiymat)))
    except (InvalidOperation, ValueError):
        return None


def _usta(usta: dict | None, ochiq: bool) -> dict | None:
    if not usta:
        return None
    natija = {'id': usta.get('id'), 'ism': yashir(usta.get('ism')) or f"Usta №{usta.get('id')}"}
    if ochiq and usta.get('telefon'):
        natija['telefon'] = usta['telefon']
    return natija


def ariza(data: dict, *, batafsil: bool = False) -> dict:
    """ArizaSerializer javobidan modelga kerakli maydonlar."""
    ochiq = data.get('status') in ALOQA_OCHIQ
    mijoz = data.get('mijoz')
    if isinstance(mijoz, dict):  # backend mijozni obyekt ko'rinishida qaytarsa ham ishlasin
        mijoz = mijoz.get('ism') or mijoz.get('first_name') or ''
    natija = {
        'id': data.get('id'),
        'status': data.get('status'),
        'status_nomi': data.get('status_nomi'),
        'kategoriya': data.get('kategoriya'),
        'usta': _usta(data.get('usta'), ochiq),
        'mijoz': str(mijoz or '') if ochiq else yashir(mijoz),
        'tavsif': data.get('tavsif'),
        'manzil': data.get('manzil'),
        'taklif_narx_som': som(data.get('taklif_narx')),
        'taklif_izoh': data.get('taklif_izoh') or None,
        'kelishilgan_narx_som': som(data.get('kelishilgan_narx')),
        'yaratilgan': data.get('yaratilgan'),
    }
    if batafsil:
        natija['rasmlar_soni'] = len(data.get('rasmlar') or [])
        natija['tarix'] = [
            {
                'vaqt': t.get('vaqt'),
                'status': t.get('yangi_status'),
                'status_nomi': t.get('yangi_status_nomi'),
                'kim': t.get('kim') if ochiq else yashir(t.get('kim')),
                'izoh': t.get('izoh') or None,
            }
            for t in data.get('tarix') or []
        ]
        sharh = data.get('sharh')
        natija['sharh'] = {'baho': sharh.get('baho'), 'matn': sharh.get('matn')} if sharh else None
    return natija
