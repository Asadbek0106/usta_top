"""Ustaning shaxsiy kabinetidagi statistika."""
from datetime import datetime

from django.db.models import Avg, Count, Q, Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone

from apps.arizalar.models import Ariza, ArizaTarixi, Sharh
from apps.core.demo import demo_foydalanuvchimi

OYLAR = ['Yan', 'Fev', 'Mar', 'Apr', 'May', 'Iyun', 'Iyul', 'Avg', 'Sen', 'Okt', 'Noy', 'Dek']


def _oy_boshlari(oxirgi, soni):
    """oxirgi oydan orqaga qarab `soni` ta oyning birinchi kuni (eskisidan yangisiga)."""
    natija = []
    yil, oy = oxirgi.year, oxirgi.month
    for _ in range(soni):
        natija.append(oxirgi.replace(year=yil, month=oy))
        oy -= 1
        if oy == 0:
            yil, oy = yil - 1, 12
    return natija[::-1]


def _som(qiymat):
    return int(qiymat or 0)


def usta_statistikasi(usta, oylar_soni=6):
    bajarildi = Q(status=Ariza.Status.BAJARILDI)
    arizalar = Ariza.objects.filter(usta=usta)

    umumiy = arizalar.aggregate(
        jami=Count('id'),
        bajarildi=Count('id', filter=bajarildi),
        daromad=Sum('kelishilgan_narx', filter=bajarildi),
    )
    holatlar = {s: 0 for s in Ariza.Status.values}
    holatlar.update(dict(arizalar.order_by().values_list('status').annotate(n=Count('id'))))

    hozir = timezone.localtime()
    shu_oy_boshi = hozir.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    shu_oy = arizalar.filter(yaratilgan__gte=shu_oy_boshi).aggregate(
        arizalar=Count('id'),
        bajarildi=Count('id', filter=bajarildi),
        daromad=Sum('kelishilgan_narx', filter=bajarildi),
    )

    # Oxirgi N oy: arizalar yuborilgan oyi bo'yicha guruhlanadi. Ariza bo'lmagan oylar ham 0 bilan chiqadi,
    # aks holda grafikda bo'shliq bo'lib qoladi.
    oylar = _oy_boshlari(shu_oy_boshi, oylar_soni)
    qatorlar = (
        arizalar.filter(yaratilgan__gte=oylar[0])
        .annotate(oy=TruncMonth('yaratilgan'))
        .order_by()
        .values('oy')
        .annotate(
            arizalar=Count('id'),
            bajarildi=Count('id', filter=bajarildi),
            daromad=Sum('kelishilgan_narx', filter=bajarildi),
        )
    )
    oy_boyicha = {}
    for q in qatorlar:
        oy = q['oy']
        if isinstance(oy, datetime):
            oy = timezone.localtime(oy) if timezone.is_aware(oy) else oy
        oy_boyicha[(oy.year, oy.month)] = q

    # Tanlangan davr bo'yicha jami: kartochkalardagi raqamlar grafik bilan bir davr va bir manbadan olinadi
    davr = arizalar.filter(yaratilgan__gte=oylar[0]).aggregate(
        arizalar=Count('id'),
        bajarildi=Count('id', filter=bajarildi),
        bekor=Count('id', filter=Q(status=Ariza.Status.BEKOR)),
        daromad=Sum('kelishilgan_narx', filter=bajarildi),
    )
    davr_yakunlangan = davr['bajarildi'] + davr['bekor']

    sharhlar = Sharh.objects.filter(ariza__usta=usta)
    baholar = {b: 0 for b in range(1, 6)}
    baholar.update(dict(sharhlar.order_by().values_list('baho').annotate(n=Count('id'))))
    reyting = sharhlar.aggregate(r=Avg('baho'))['r']

    yakunlangan = holatlar[Ariza.Status.BAJARILDI] + holatlar[Ariza.Status.BEKOR]

    return {
        # DEBUG rejimidagi demo_data ustasi: interfeys raqamlarni "Demo" belgisi bilan ko'rsatadi
        'demo': demo_foydalanuvchimi(usta.user),
        'jami_arizalar': umumiy['jami'],
        'holatlar': holatlar,
        'daromad': _som(umumiy['daromad']),
        # Yakunlangan arizalarning (bajarilgan + bekor qilingan) qanchasi bajarilgan
        'bajarish_foizi': round(100 * holatlar[Ariza.Status.BAJARILDI] / yakunlangan) if yakunlangan else None,
        # Grafik bilan bir xil davr (oxirgi N oy, ariza yuborilgan sana bo'yicha). Daromad — bajarilgan
        # arizalarning kelishilgan narxlari yig'indisi (to'lov platforma orqali o'tmaydi, bu hisob-kitob emas)
        'davr': {
            'oylar_soni': oylar_soni,
            'boshi': oylar[0].date().isoformat(),
            'arizalar': davr['arizalar'],
            'bajarildi': davr['bajarildi'],
            'bekor': davr['bekor'],
            'daromad': _som(davr['daromad']),
            'bajarish_foizi': round(100 * davr['bajarildi'] / davr_yakunlangan) if davr_yakunlangan else None,
        },
        'shu_oy': {
            'arizalar': shu_oy['arizalar'],
            'bajarildi': shu_oy['bajarildi'],
            'daromad': _som(shu_oy['daromad']),
        },
        'oylar': [
            {
                'oy': f'{oy.year}-{oy.month:02d}',
                'nomi': OYLAR[oy.month - 1],
                'arizalar': oy_boyicha.get((oy.year, oy.month), {}).get('arizalar', 0),
                'bajarildi': oy_boyicha.get((oy.year, oy.month), {}).get('bajarildi', 0),
                'daromad': _som(oy_boyicha.get((oy.year, oy.month), {}).get('daromad')),
            }
            for oy in oylar
        ],
        'reyting': round(reyting, 1) if reyting is not None else None,
        'sharhlar_soni': sum(baholar.values()),
        'baholar': {str(b): n for b, n in baholar.items()},
        'kategoriyalar': [
            {'nomi': nomi, 'soni': soni}
            for nomi, soni in arizalar.order_by().values('kategoriya__nomi')
            .annotate(soni=Count('id'))
            .order_by('-soni', 'kategoriya__nomi')
            .values_list('kategoriya__nomi', 'soni')
        ],
    }


# Javob tezligi kamida shuncha arizadan hisoblanadi: bitta-ikkita tasodifiy holat ustani yomon ko'rsatmasin
JAVOB_VAQTI_KAMIDA = 3
JAVOB_VAQTI_OXIRGI = 20


def javob_vaqti_daqiqa(usta):
    """Usta odatda necha daqiqada narx aytadi: oxirgi arizalardagi birinchi taklifgacha vaqtning medianasi.

    O'rtacha emas, mediana: bitta unutilgan ariza (3 kun) ustaning odatdagi tezligini buzib ko'rsatmaydi.
    Yetarli ma'lumot bo'lmasa None.
    """
    takliflar = (
        ArizaTarixi.objects
        .filter(ariza__usta=usta, yangi_status=Ariza.Status.NARX_TAKLIF, eski_status=Ariza.Status.YANGI)
        .order_by('-ariza_id', 'vaqt')
        .values_list('ariza_id', 'vaqt', 'ariza__yaratilgan')
    )
    birinchi = {}
    for ariza_id, vaqt, yaratilgan in takliflar[:JAVOB_VAQTI_OXIRGI * 3]:
        birinchi.setdefault(ariza_id, (vaqt - yaratilgan).total_seconds() / 60)
    daqiqalar = sorted(max(d, 0) for d in list(birinchi.values())[:JAVOB_VAQTI_OXIRGI])
    if len(daqiqalar) < JAVOB_VAQTI_KAMIDA:
        return None
    orta = len(daqiqalar) // 2
    mediana = daqiqalar[orta] if len(daqiqalar) % 2 else (daqiqalar[orta - 1] + daqiqalar[orta]) / 2
    return round(mediana)
