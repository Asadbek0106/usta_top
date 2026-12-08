"""Telefon raqam narx kelishilmaguncha hech qachon natijaga chiqmasligi (API qaytarsa ham)."""
import pytest

from mcp_server import xavfsizlik

USTA_TEL = '+998900000001'
MIJOZ_TEL = '+998910000001'


def api_javobi(status):
    return {
        'id': 7, 'status': status, 'status_nomi': status, 'kategoriya': 'Santexnik',
        'usta': {'id': 3, 'ism': '', 'telefon': USTA_TEL},
        'mijoz': MIJOZ_TEL,  # ismi yo'q mijozning StringRelatedField'i telefon qaytaradi
        'tavsif': 'Kran oqyapti', 'manzil': 'Chilonzor',
        'taklif_narx': '150000.00', 'taklif_izoh': '', 'kelishilgan_narx': None,
        'tarix': [{'yangi_status': status, 'yangi_status_nomi': status, 'kim': MIJOZ_TEL, 'izoh': '', 'vaqt': 'x'}],
        'rasmlar': [], 'sharh': None, 'yaratilgan': 'x',
    }


@pytest.mark.parametrize('status', ['yangi', 'narx_taklif', 'bekor'])
def test_kelishilmagan_arizada_telefon_yoq(status):
    natija = str(xavfsizlik.ariza(api_javobi(status), batafsil=True))
    assert USTA_TEL not in natija
    assert MIJOZ_TEL not in natija


@pytest.mark.parametrize('status', ['qabul', 'bajarildi'])
def test_kelishilgan_arizada_usta_telefoni_ochiq(status):
    natija = xavfsizlik.ariza(api_javobi(status))
    assert natija['usta']['telefon'] == USTA_TEL


def test_narx_butun_som():
    assert xavfsizlik.ariza(api_javobi('narx_taklif'))['taklif_narx_som'] == 150000
    assert xavfsizlik.som(None) is None
    assert xavfsizlik.som('xato') is None


def test_ismsiz_usta_raqam_bilan_nomlanmaydi():
    assert xavfsizlik.ariza(api_javobi('yangi'))['usta']['ism'] == 'Usta №3'
