import random
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.arizalar.models import Ariza, ArizaTarixi, Sharh
from apps.core.demo import MIJOZ_TELEFON_PREFIKSI, USTA_TELEFON_PREFIKSI
from apps.ustalar.models import Ish, Kategoriya, Shahar, Usta, Xizmat
from apps.ustalar.portfolio import ish_yaratish

from ._namuna_rasmlar import namuna_rasm

SHAHARLAR = ['Toshkent', 'Samarqand', 'Buxoro', 'Andijon', 'Namangan']
KATEGORIYALAR = [
    ('Santexnik', 'santexnik'),
    ('Elektrik', 'elektrik'),
    ('Kafelchi', 'kafelchi'),
    ('Konditsioner ustasi', 'konditsioner'),
    ('Mebelchi', 'mebelchi'),
]
PAROL = 'Demo12345!'

# Taqdimotda haqiqiy platformadek ko'rinishi uchun: o'zbekcha ismlar, tavsiflar va sharhlar
USTALAR = [
    ('Jasur', 'Karimov', "Santexnika va isitish tizimlari. Kran, unitaz, suv isitgich o'rnatish va ta'mirlash."),
    ('Bekzod', "To'xtayev", "Uy va ofis elektr tarmoqlari: rozetka, avtomat, yoritish. Ishga kafolat beraman."),
    ('Sardor', 'Rahimov', "Kafel va laminat yotqizish. Hammom va oshxonani to'liq ta'mirlash."),
    ('Otabek', 'Yusupov', "Konditsioner o'rnatish, tozalash va freon to'ldirish. Barcha markalar bilan ishlayman."),
    ('Dilshod', 'Nazarov', "Buyurtma asosida oshxona va shkaf mebellari, eski mebelni ta'mirlash."),
    ('Rustam', 'Ergashev', "Elektrik va santexnik ishlar. Shoshilinch chaqiruvlarga tez boraman."),
    ('Akmal', 'Sobirov', "Kafelchi, 10 yildan ortiq tajriba. Toza va aniq ish."),
    ('Shoxrux', 'Aliyev', "Mebel yig'ish va o'rnatish, IKEA va boshqa mebellar."),
    ('Farrux', 'Mirzayev', "Konditsioner va maishiy texnika ustasi."),
    ('Ulug\'bek', 'Qodirov', "Santexnik, quvurlarni almashtirish."),
]
MIJOZLAR = ['Nodira', 'Aziz', 'Malika', 'Timur', 'Gulnoza']
SHARHLAR = {
    5: ["Hammasi a'lo, o'z vaqtida keldi va tez bajardi.", "Narxni oldindan aytgani yoqdi, keyin hech narsa qo'shmadi.",
        "Juda toza ishladi, tavsiya qilaman."],
    4: ["Ish yaxshi, faqat biroz kechikib keldi.", "Sifatli bajardi, narxi ham o'rtacha."],
    3: ["Ish bajarildi, lekin ikki marta chaqirishga to'g'ri keldi."],
}
TAVSIFLAR = {
    'santexnik': "Oshxonadagi kran oqyapti, almashtirish kerak",
    'elektrik': "Yotoqxonada ikkita rozetka ishlamayapti",
    'kafelchi': "Hammom polini kafel bilan yotqizish, taxminan 6 kv.m",
    'konditsioner': "Konditsionerni tozalash va freon tekshirish",
    'mebelchi': "Shkaf eshigi qiyshayib qolgan, tuzatish kerak",
}
# Portfolio ishlari: (kategoriya slug, sarlavha, tavsif)
PORTFOLIO = {
    'santexnik': [("Oshxonada kran va sifon almashtirish",
                   "Eski kran olib tashlandi, yangi aralashtirgich va sifon o'rnatildi."),
                  ("Hammomda rakovina o'rnatish", "Rakovina, kran va quvurlar ulandi, oqish tekshirildi.")],
    'elektrik': [("Yotoqxonada rozetka va yoritish", "Ikkita rozetka va kalit almashtirildi, simlar yangilandi."),
                 ("Koridorda yangi rozetkalar", "Devorga yashirin sim tortildi, 3 ta rozetka chiqarildi.")],
    'kafelchi': [("Hammom polini kafel bilan qoplash", "6 kv.m pol, eski qoplama olib tashlanib tekislandi."),
                 ("Oshxona fartugi", "Ish stoli ustidagi devor kafel bilan qoplandi."),
                 ("Hammom devorlari", "Shiftgacha kafel, chok rangi mijoz bilan kelishildi.")],
    'konditsioner': [("Konditsioner o'rnatish", "Ichki va tashqi blok o'rnatildi, freon tekshirildi."),
                     ("Konditsionerni tozalash", "Filtrlar va radiator yuvildi, drenaj tozalandi.")],
    'mebelchi': [("Buyurtma asosida shkaf", "Uch eshikli shkaf, o'lcham bo'yicha yasaldi va o'rnatildi."),
                 ("Oshxona mebelini yig'ish", "Tayyor mebel yig'ildi, eshiklar sozlandi.")],
}

MANZILLAR = ["Chilonzor tumani, 9-kvartal", "Yunusobod tumani, 4-mavze", "Mirzo Ulug'bek tumani",
             "Sergeli tumani, 7-mavze", "Yakkasaroy tumani"]


class Command(BaseCommand):
    help = "Sinov uchun demo ma'lumotlar yaratadi (qayta ishga tushirsa ham dublikat qilmaydi)"

    def foydalanuvchi(self, telefon, ism, familiya=''):
        user = User.objects.filter(telefon=telefon).first()
        return user or User.objects.create_user(telefon, PAROL, first_name=ism, last_name=familiya)

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("demo_data faqat DEBUG=True rejimida ishlaydi (production'da ishlatilmaydi).")
        self.yarat()

    @transaction.atomic
    def yarat(self):
        random.seed(42)

        shaharlar = [Shahar.objects.get_or_create(nomi=nomi)[0] for nomi in SHAHARLAR]
        kategoriyalar = [
            Kategoriya.objects.get_or_create(slug=slug, defaults={'nomi': nomi})[0]
            for nomi, slug in KATEGORIYALAR
        ]

        ustalar = []
        for i in range(1, 11):
            ism, familiya, tavsif = USTALAR[i - 1]
            user = self.foydalanuvchi(f'{USTA_TELEFON_PREFIKSI}{i:04d}', ism, familiya)
            usta, _ = Usta.objects.get_or_create(
                user=user,
                defaults={
                    'shahar': random.choice(shaharlar),
                    'tavsif': tavsif,
                    'tasdiqlangan': i <= 8,
                },
            )
            for kategoriya in random.sample(kategoriyalar, 2):
                Xizmat.objects.get_or_create(
                    usta=usta,
                    kategoriya=kategoriya,
                    defaults={
                        'narx_dan': Decimal(random.randrange(50, 500) * 1000),
                        'tajriba': random.randint(1, 15),
                    },
                )
            ustalar.append(usta)

        mijozlar = [self.foydalanuvchi(f'{MIJOZ_TELEFON_PREFIKSI}{i:04d}', MIJOZLAR[i - 1]) for i in range(1, 6)]

        if not Ariza.objects.exists():
            tasdiqlangan_ustalar = [u for u in ustalar if u.tasdiqlangan]
            hozir = timezone.now()
            # Har bir ustaning o'z tezligi: kimdir 20 daqiqada, kimdir yarim kunda narx aytadi
            tezlik = {u.pk: random.choice([20, 40, 75, 150, 360]) for u in tasdiqlangan_ustalar}
            for _ in range(60):
                usta = random.choice(tasdiqlangan_ustalar)
                xizmat = random.choice(list(usta.xizmatlar.all()))
                status = random.choice(Ariza.Status.values)
                mijoz = random.choice(mijozlar)
                # Arizalar oxirgi ~6 oyga tarqatiladi: ustaning statistikasida oylar bo'yicha grafik chiqishi uchun
                yaratilgan = hozir - timedelta(days=random.randint(0, 170), hours=random.randint(0, 23))
                yangilangan = min(hozir, yaratilgan + timedelta(days=random.randint(1, 5)))
                narx = taklif = None
                if status in (Ariza.Status.NARX_TAKLIF, Ariza.Status.QABUL, Ariza.Status.BAJARILDI):
                    taklif = xizmat.narx_dan + Decimal(random.randrange(0, 20) * 10000)
                if status in (Ariza.Status.QABUL, Ariza.Status.BAJARILDI):
                    narx = taklif
                ariza = Ariza.objects.create(
                    mijoz=mijoz,
                    usta=usta,
                    kategoriya=xizmat.kategoriya,
                    tavsif=TAVSIFLAR.get(xizmat.kategoriya.slug, "Uyda ta'mirlash ishi kerak"),
                    manzil=random.choice(MANZILLAR),
                    status=status,
                    taklif_narx=taklif,
                    kelishilgan_narx=narx,
                )
                Ariza.objects.filter(pk=ariza.pk).update(yaratilgan=yaratilgan, yangilangan=yangilangan)

                tarix = [ArizaTarixi(ariza=ariza, yangi_status=Ariza.Status.YANGI, kim=mijoz, vaqt=yaratilgan)]
                taklif_vaqti = yaratilgan + timedelta(
                    minutes=random.randint(tezlik[usta.pk] // 2, tezlik[usta.pk] * 2))
                if taklif is not None:
                    tarix.append(ArizaTarixi(ariza=ariza, eski_status=Ariza.Status.YANGI,
                                             yangi_status=Ariza.Status.NARX_TAKLIF, kim=usta.user,
                                             izoh=f"Taklif: {int(taklif):,} so'm".replace(',', ' '),
                                             vaqt=taklif_vaqti))
                if status in (Ariza.Status.QABUL, Ariza.Status.BAJARILDI):
                    tarix.append(ArizaTarixi(ariza=ariza, eski_status=Ariza.Status.NARX_TAKLIF,
                                             yangi_status=Ariza.Status.QABUL, kim=mijoz,
                                             vaqt=taklif_vaqti + (yangilangan - taklif_vaqti) / 2))
                if status == Ariza.Status.BAJARILDI:
                    tarix.append(ArizaTarixi(ariza=ariza, eski_status=Ariza.Status.QABUL,
                                             yangi_status=Ariza.Status.BAJARILDI, kim=usta.user, vaqt=yangilangan))
                if status == Ariza.Status.BEKOR:
                    tarix.append(ArizaTarixi(ariza=ariza, eski_status=Ariza.Status.YANGI,
                                             yangi_status=Ariza.Status.BEKOR, kim=mijoz, vaqt=yangilangan))
                ArizaTarixi.objects.bulk_create(tarix)

                if status == Ariza.Status.BAJARILDI:
                    javob = random.random() < 0.5
                    baho = random.choice([3, 4, 4, 5, 5, 5])
                    sharh = Sharh.objects.create(
                        ariza=ariza, baho=baho, matn=random.choice(SHARHLAR[baho]),
                        usta_javobi="Rahmat! Yana murojaat qiling." if javob else '',
                        javob_vaqti=yangilangan + timedelta(hours=3) if javob else None,
                    )
                    Sharh.objects.filter(pk=sharh.pk).update(yaratilgan=yangilangan)

        if not Ish.objects.exists():
            self.portfolio_yarat(ustalar)

        self.stdout.write(self.style.SUCCESS(
            f"Tayyor: {Usta.objects.count()} usta, {User.objects.count()} foydalanuvchi, "
            f"{Ish.objects.count()} portfolio ishi, "
            f"{Ariza.objects.count()} ariza, {Sharh.objects.count()} sharh. Parol: {PAROL}"
        ))

    def portfolio_yarat(self, ustalar):
        """Tasdiqlangan ustalarning ko'piga 1–3 ta ish. Bittasi bajarilgan arizaga bog'lanadi (ishonch belgisi)."""
        variant = 0
        for usta in [u for u in ustalar if u.tasdiqlangan][:6]:
            for xizmat in usta.xizmatlar.select_related('kategoriya'):
                namunalar = PORTFOLIO.get(xizmat.kategoriya.slug, [])
                for sarlavha, tavsif in namunalar[:random.randint(1, 2)]:
                    ariza = (Ariza.objects.filter(usta=usta, kategoriya=xizmat.kategoriya,
                                                  status=Ariza.Status.BAJARILDI, portfolio_ishi__isnull=True)
                             .first())
                    rasmlar = [namuna_rasm(xizmat.kategoriya.slug, variant + k) for k in range(random.randint(1, 3))]
                    variant += 3
                    narx = ariza.kelishilgan_narx if ariza else xizmat.narx_dan + random.randrange(2, 10) * 50000
                    ish_yaratish(
                        usta, rasmlar=rasmlar, kategoriya=xizmat.kategoriya, sarlavha=sarlavha, tavsif=tavsif,
                        narx=narx, ariza=ariza,
                    )
