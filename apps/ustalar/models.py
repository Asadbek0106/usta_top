import uuid

from django.conf import settings
from django.db import models, transaction
from django.db.models import Avg, Count, OuterRef, Subquery
from django.db.models.functions import Coalesce, Round
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.utils import timezone

from apps.core.models import TimeStampedModel


class Shahar(models.Model):
    nomi = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name = "Shahar"
        verbose_name_plural = "Shaharlar"
        ordering = ['nomi']

    def __str__(self):
        return self.nomi


class Kategoriya(models.Model):
    nomi = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    faol = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"
        ordering = ['nomi']

    def __str__(self):
        return self.nomi


class UstaQuerySet(models.QuerySet):
    def faol(self):
        return self.filter(tasdiqlangan=True, user__is_active=True)

    def reyting_bilan(self):
        return self.annotate(
            reyting=Round(Avg('arizalar__sharh__baho'), 1),
            sharhlar_soni=Count('arizalar__sharh', distinct=True),
        )

    def ishonch_bilan(self):
        """Ishonch ko'rsatkichlari: bajarilgan arizalar va portfolio ishlari soni."""
        from apps.arizalar.models import Ariza  # aylanma import bo'lmasligi uchun

        def soni(qs):
            return Coalesce(Subquery(qs.order_by().values('usta').annotate(n=Count('pk')).values('n')), 0)

        return self.annotate(
            bajarilgan_soni=soni(Ariza.objects.filter(usta=OuterRef('pk'), status=Ariza.Status.BAJARILDI)),
            ishlar_soni=soni(Ish.objects.filter(usta=OuterRef('pk'), yashirilgan=False)),
        )

    def narx_bilan(self):
        # Subquery: Count/Avg bilan bitta so'rovda JOIN qilinsa qatorlar ko'payib ketadi
        xizmatlar = Xizmat.objects.filter(usta=OuterRef('pk'))
        return self.annotate(
            eng_arzon=Subquery(xizmatlar.order_by('narx_dan').values('narx_dan')[:1]),
            tajriba_yil=Subquery(xizmatlar.order_by('-tajriba').values('tajriba')[:1]),
        )


class Usta(TimeStampedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='usta_profil',
    )
    shahar = models.ForeignKey(Shahar, on_delete=models.PROTECT, related_name='ustalar')
    kategoriyalar = models.ManyToManyField(
        Kategoriya,
        through='Xizmat',
        related_name='ustalar',
    )
    tavsif = models.TextField(blank=True)
    tasdiqlangan = models.BooleanField(default=False)

    objects = UstaQuerySet.as_manager()

    class Meta:
        verbose_name = "Usta"
        verbose_name_plural = "Ustalar"
        ordering = ['-yaratilgan']

    def __str__(self):
        return str(self.user)


class Xizmat(models.Model):
    usta = models.ForeignKey(Usta, on_delete=models.CASCADE, related_name='xizmatlar')
    kategoriya = models.ForeignKey(Kategoriya, on_delete=models.PROTECT, related_name='xizmatlar')
    narx_dan = models.DecimalField(max_digits=12, decimal_places=2)
    tajriba = models.PositiveSmallIntegerField(default=0, help_text="Yil")

    class Meta:
        verbose_name = "Xizmat"
        verbose_name_plural = "Xizmatlar"
        constraints = [
            models.UniqueConstraint(fields=['usta', 'kategoriya'], name='usta_kategoriya_unique'),
            models.CheckConstraint(condition=models.Q(narx_dan__gte=0), name='narx_manfiy_emas'),
        ]

    def __str__(self):
        return f"{self.usta} — {self.kategoriya}"


class Sevimli(models.Model):
    """Mijoz keyinroq qayta topish uchun saqlab qo'ygan usta."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sevimli_ustalar',
    )
    usta = models.ForeignKey(Usta, on_delete=models.CASCADE, related_name='sevimlilar')
    yaratilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Sevimli usta"
        verbose_name_plural = "Sevimli ustalar"
        ordering = ['-yaratilgan']
        constraints = [
            models.UniqueConstraint(fields=['user', 'usta'], name='sevimli_unique'),
        ]

    def __str__(self):
        return f"{self.user} ♥ {self.usta}"


def portfolio_rasm_yoli(instance, filename):
    """Rasm har doim JPEG'ga qayta saqlanadi, nomi tasodifiy: asl fayl nomi (shaxsiy bo'lishi mumkin) saqlanmaydi."""
    return f'portfolio/{timezone.now():%Y/%m}/{uuid.uuid4().hex}.jpg'


def portfolio_kichik_yoli(instance, filename):
    return f'portfolio/{timezone.now():%Y/%m}/{uuid.uuid4().hex}_k.jpg'


class IshQuerySet(models.QuerySet):
    def korinadigan(self):
        return self.filter(yashirilgan=False)


class Ish(TimeStampedModel):
    """Ustaning portfoliosidagi bajargan ishi: mijoz usta tanlashda shunga qaraydi.

    Ish platformadagi bajarilgan arizaga bog'langan bo'lsa, u "platforma orqali bajarilgan" deb
    ko'rsatiladi: bu usta internetdan olingan rasmni qo'ymaganining eng ishonchli belgisi.
    """

    usta = models.ForeignKey(Usta, on_delete=models.CASCADE, related_name='ishlar')
    kategoriya = models.ForeignKey(Kategoriya, on_delete=models.PROTECT, related_name='ishlar')
    sarlavha = models.CharField("Sarlavha", max_length=120)
    tavsif = models.TextField("Tavsif", blank=True)
    narx = models.DecimalField("Narxi", max_digits=12, decimal_places=2, null=True, blank=True)
    ariza = models.OneToOneField(
        'arizalar.Ariza', on_delete=models.SET_NULL, null=True, blank=True, related_name='portfolio_ishi',
        verbose_name="Bog'langan ariza",
    )
    tartib = models.PositiveIntegerField("Tartib", default=0)
    yashirilgan = models.BooleanField(
        "Yashirilgan", default=False, help_text="Admin yashirsa, ish usta sahifasida ko'rinmaydi.",
    )

    objects = IshQuerySet.as_manager()

    class Meta:
        verbose_name = "Portfolio ishi"
        verbose_name_plural = "Portfolio ishlari"
        ordering = ['tartib', '-yaratilgan']
        indexes = [models.Index(fields=['usta', 'yashirilgan', 'tartib'])]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(narx__isnull=True) | models.Q(narx__gte=0), name='ish_narx_manfiy_emas',
            ),
        ]

    def __str__(self):
        return self.sarlavha

    @property
    def tasdiqlangan(self):
        return self.ariza_id is not None


class IshRasm(models.Model):
    ish = models.ForeignKey(Ish, on_delete=models.CASCADE, related_name='rasmlar')
    rasm = models.ImageField("Rasm", upload_to=portfolio_rasm_yoli)
    kichik = models.ImageField("Kichik nusxa", upload_to=portfolio_kichik_yoli)
    tartib = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = "Ish rasmi"
        verbose_name_plural = "Ish rasmlari"
        ordering = ['tartib', 'pk']

    def __str__(self):
        return f"{self.ish} rasmi"


@receiver(post_delete, sender=IshRasm)
def ish_rasmi_fayllarini_ochir(sender, instance, **kwargs):
    """Rasm (yoki butun ish, yoki usta) o'chirilganda fayllar diskda qolib ketmasin.

    Fayl tranzaksiya muvaffaqiyatli tugagandan keyin o'chiriladi: o'chirish bekor bo'lsa, fayl ham qoladi.
    """
    fayllar = [f for f in (instance.rasm, instance.kichik) if f]

    def ochir():
        for fayl in fayllar:
            fayl.storage.delete(fayl.name)

    transaction.on_commit(ochir)
