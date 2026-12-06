"""AI yordamchi chaqira oladigan asboblar (Claude tool use).

Ma'lumot promptga qo'lda yozilmaydi: Claude kerakli asbobni chaqiradi, biz bazadan haqiqiy
natijani qaytaramiz. Shunda bot hech qachon eskirgan narx yoki mavjud bo'lmagan ustani aytmaydi.

Maxfiylik: natijaga telefon raqam hech qachon kirmaydi. Platformada usta raqami faqat narx
kelishilgandan keyin ochiladi, bot bu qoidani chetlab o'tishga yo'l bo'lmasligi kerak.
Usta o'z tavsifiga yoki mijoz sharhga raqam yozib qo'ygan bo'lsa ham, u yashiriladi.
"""
import re

from django.conf import settings
from django.db.models import F, OuterRef, Q, Subquery

from apps.arizalar.models import Sharh
from apps.ustalar.models import Kategoriya, Shahar, Usta, Xizmat

QIDIRUV_CHEGARASI = 5
MATN_CHEGARASI = 400

# +998 90 123 45 67, 901234567, 90-123-45-67 kabi ketma-ket 7+ raqamli yozuvlar
_TELEFON = re.compile(r'\+?\d[\d\s\-().]{6,}\d')

ASBOBLAR = [
    {
        'name': 'kategoriyalar_royxati',
        'description': (
            "Platformadagi barcha xizmat turlari (kategoriyalar). Mijoz qanday usta kerakligini "
            "aytganda uni aniq kategoriyaga moslash uchun yoki 'qanday xizmatlar bor?' degan savolga."
        ),
        'input_schema': {'type': 'object', 'properties': {}},
    },
    {
        'name': 'shaharlar_royxati',
        'description': "Ustalar ishlaydigan shaharlar ro'yxati.",
        'input_schema': {'type': 'object', 'properties': {}},
    },
    {
        'name': 'ustalarni_qidir',
        'description': (
            "Tasdiqlangan ustalarni qidiradi va eng mos 5 tasini qaytaradi: ismi, reytingi, shu xizmat "
            "uchun boshlang'ich narxi, tajribasi va saytdagi sahifasi. Mijoz usta so'raganda chaqir."
        ),
        'input_schema': {
            'type': 'object',
            'properties': {
                'kategoriya': {
                    'type': 'string',
                    'description': "Kategoriya slug'i yoki nomi, masalan 'santexnik'.",
                },
                'shahar': {'type': 'string', 'description': "Shahar nomi. Mijoz aytmagan bo'lsa berma."},
                'narx_max': {
                    'type': 'integer',
                    'description': "So'mda eng yuqori boshlang'ich narx, agar mijoz byudjet aytgan bo'lsa.",
                },
                'saralash': {
                    'type': 'string',
                    'enum': ['reyting', 'arzon', 'tajriba'],
                    'description': "Sukut bo'yicha reyting.",
                },
            },
            'required': ['kategoriya'],
        },
    },
    {
        'name': 'usta_haqida',
        'description': (
            "Bitta usta haqida batafsil: xizmatlari va narxlari, tavsifi, oxirgi sharhlar. "
            "Mijoz qidiruv natijasidagi aniq usta haqida so'raganda chaqir."
        ),
        'input_schema': {
            'type': 'object',
            'properties': {'usta_id': {'type': 'integer', 'description': "ustalarni_qidir qaytargan id"}},
            'required': ['usta_id'],
        },
    },
]


def _yashir(matn):
    """Matndagi telefon raqamlarni yashiradi va uzunligini cheklaydi."""
    return _TELEFON.sub('[yashirilgan]', matn or '')[:MATN_CHEGARASI]


def _som(qiymat):
    return int(qiymat) if qiymat is not None else None


def _havola(usta_id):
    manzil = settings.FRONTEND_URL.rstrip('/')
    return f'{manzil}/ustalar/{usta_id}' if manzil else None


def _ism(usta):
    # User.__str__ ism bo'lmasa telefonni qaytaradi — shuning uchun undan foydalanmaymiz
    return usta.user.get_full_name().strip() or f'Usta №{usta.pk}'


def _kategoriya_top(qiymat):
    qiymat = (qiymat or '').strip()
    faol = Kategoriya.objects.filter(faol=True)
    return (
        faol.filter(slug__iexact=qiymat).first()
        or faol.filter(nomi__iexact=qiymat).first()
        or faol.filter(Q(nomi__icontains=qiymat) | Q(slug__icontains=qiymat)).first()
    )


def kategoriyalar_royxati():
    return {'kategoriyalar': list(Kategoriya.objects.filter(faol=True).values('nomi', 'slug'))}


def shaharlar_royxati():
    return {'shaharlar': list(Shahar.objects.values_list('nomi', flat=True))}


def ustalarni_qidir(kategoriya, shahar=None, narx_max=None, saralash='reyting'):
    kat = _kategoriya_top(kategoriya)
    if kat is None:
        return {'xato': "Bunday kategoriya topilmadi", **kategoriyalar_royxati()}

    # Narx va tajriba aynan shu kategoriyadagi xizmatdan olinadi
    xizmat = Xizmat.objects.filter(usta=OuterRef('pk'), kategoriya=kat)
    shart = Q(xizmatlar__kategoriya=kat)
    if narx_max:
        shart &= Q(xizmatlar__narx_dan__lte=narx_max)  # ikkala shart bitta xizmatga tegishli

    qs = (
        Usta.objects.faol().filter(shart).reyting_bilan()
        .annotate(
            narx_dan=Subquery(xizmat.values('narx_dan')[:1]),
            tajriba=Subquery(xizmat.values('tajriba')[:1]),
        )
        .select_related('user', 'shahar')
    )
    if shahar:
        qs = qs.filter(shahar__nomi__icontains=shahar.strip())

    tartib = {
        'arzon': [F('narx_dan').asc(), F('reyting').desc(nulls_last=True)],
        'tajriba': [F('tajriba').desc(), F('reyting').desc(nulls_last=True)],
    }.get(saralash, [F('reyting').desc(nulls_last=True), F('sharhlar_soni').desc()])
    qs = qs.order_by(*tartib, 'pk')

    jami = qs.count()
    return {
        'kategoriya': kat.nomi,
        'shahar': shahar or None,
        'jami_topildi': jami,
        'ustalar': [
            {
                'id': u.pk,
                'ism': _ism(u),
                'shahar': u.shahar.nomi,
                'reyting': float(u.reyting) if u.reyting is not None else None,
                'sharhlar_soni': u.sharhlar_soni,
                'narx_dan_som': _som(u.narx_dan),
                'tajriba_yil': u.tajriba,
                'sahifa': _havola(u.pk),
            }
            for u in qs[:QIDIRUV_CHEGARASI]
        ],
    }


def usta_haqida(usta_id):
    usta = Usta.objects.faol().reyting_bilan().select_related('user', 'shahar').filter(pk=usta_id).first()
    if usta is None:
        return {'xato': "Bunday usta topilmadi"}
    xizmatlar = usta.xizmatlar.select_related('kategoriya').order_by('narx_dan')
    sharhlar = Sharh.objects.filter(ariza__usta=usta).order_by('-yaratilgan')[:3]
    return {
        'id': usta.pk,
        'ism': _ism(usta),
        'shahar': usta.shahar.nomi,
        'tavsif': _yashir(usta.tavsif),
        'reyting': float(usta.reyting) if usta.reyting is not None else None,
        'sharhlar_soni': usta.sharhlar_soni,
        'xizmatlar': [
            {'kategoriya': x.kategoriya.nomi, 'narx_dan_som': _som(x.narx_dan), 'tajriba_yil': x.tajriba}
            for x in xizmatlar
        ],
        # Mijozning ismi ham berilmaydi: sharh faqat baho va matn
        'oxirgi_sharhlar': [{'baho': s.baho, 'matn': _yashir(s.matn)} for s in sharhlar],
        'sahifa': _havola(usta.pk),
    }


_FUNKSIYALAR = {
    'kategoriyalar_royxati': kategoriyalar_royxati,
    'shaharlar_royxati': shaharlar_royxati,
    'ustalarni_qidir': ustalarni_qidir,
    'usta_haqida': usta_haqida,
}


def bajar(nom, kirish):
    """Claude so'ragan asbobni bajaradi. Noma'lum asbob yoki noto'g'ri argument saytni yiqitmaydi."""
    funksiya = _FUNKSIYALAR.get(nom)
    if funksiya is None:
        return {'xato': f"Noma'lum asbob: {nom}"}
    try:
        return funksiya(**(kirish or {}))
    except (TypeError, ValueError):
        return {'xato': "Noto'g'ri argumentlar"}
