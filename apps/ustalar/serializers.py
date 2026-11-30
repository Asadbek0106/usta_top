from django.conf import settings
from django.db import transaction
from rest_framework import serializers

from .models import Ish, IshRasm, Kategoriya, Shahar, Usta, Xizmat
from .services import javob_vaqti_daqiqa


class ShaharSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shahar
        fields = ('id', 'nomi')


class KategoriyaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Kategoriya
        fields = ('id', 'nomi', 'slug')


class XizmatSerializer(serializers.ModelSerializer):
    kategoriya = KategoriyaSerializer(read_only=True)
    kategoriya_id = serializers.PrimaryKeyRelatedField(
        queryset=Kategoriya.objects.filter(faol=True),
        source='kategoriya',
        write_only=True,
    )

    class Meta:
        model = Xizmat
        fields = ('id', 'kategoriya', 'kategoriya_id', 'narx_dan', 'tajriba')
        extra_kwargs = {'narx_dan': {'min_value': 0}}


class XizmatimSerializer(XizmatSerializer):
    """Usta o'z xizmatlarini boshqarishi uchun (/xizmatlarim/)."""

    def validate(self, attrs):
        usta = self.context['request'].user.usta_profil
        kategoriya = attrs.get('kategoriya')
        if kategoriya is not None:
            takror = usta.xizmatlar.filter(kategoriya=kategoriya)
            if self.instance is not None:
                takror = takror.exclude(pk=self.instance.pk)
            if takror.exists():
                raise serializers.ValidationError(
                    {'kategoriya_id': "Bu kategoriyada sizda allaqachon xizmat bor."}
                )
        return attrs


class UstaListSerializer(serializers.ModelSerializer):
    ism = serializers.CharField(source='user.get_full_name', read_only=True)
    shahar = serializers.StringRelatedField()
    kategoriyalar = serializers.StringRelatedField(many=True)
    reyting = serializers.FloatField(read_only=True)
    sharhlar_soni = serializers.IntegerField(read_only=True)
    eng_arzon = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True, default=None,
                                         help_text="Ustaning eng arzon xizmati qaysi narxdan boshlanadi")
    tajriba_yil = serializers.IntegerField(read_only=True, default=None, help_text="Eng katta tajriba, yil")
    # Kirgan foydalanuvchi shu ustani saqlab qo'yganmi (mehmon uchun doim false)
    sevimli = serializers.BooleanField(read_only=True, default=False)
    bajarilgan_soni = serializers.IntegerField(read_only=True, default=0,
                                               help_text="Platforma orqali bajarilgan arizalar soni")
    ishlar_soni = serializers.IntegerField(read_only=True, default=0, help_text="Portfoliodagi ishlar soni")
    muqovalar = serializers.SerializerMethodField(help_text="Portfoliodan 3 tagacha kichik rasm (katalog uchun)")

    class Meta:
        model = Usta
        fields = ('id', 'ism', 'shahar', 'kategoriyalar', 'reyting', 'sharhlar_soni',
                  'eng_arzon', 'tajriba_yil', 'sevimli', 'bajarilgan_soni', 'ishlar_soni', 'muqovalar')

    def get_muqovalar(self, obj) -> list[str]:
        ishlar = getattr(obj, 'korinadigan_ishlar', None) or []
        natija = []
        for ish in ishlar[:3]:
            rasmlar = list(ish.rasmlar.all())
            if rasmlar:
                natija.append(rasmlar[0].kichik.url)
        return natija


class UstaDetailSerializer(UstaListSerializer):
    # Telefon raqam bu yerda berilmaydi: usta sahifasi hammaga ochiq va raqamlarni skript bilan
    # yig'ib olish mumkin edi. Mijoz raqamni arizasi orqali oladi.
    menikimi = serializers.SerializerMethodField(help_text="So'rov yuborgan foydalanuvchining o'z profilimi")
    shahar = ShaharSerializer(read_only=True)
    xizmatlar = XizmatSerializer(many=True, read_only=True)

    javob_vaqti = serializers.SerializerMethodField(
        help_text="Usta odatda necha daqiqada narx aytadi (mediana). Ma'lumot kam bo'lsa null",
    )

    class Meta(UstaListSerializer.Meta):
        fields = ('id', 'ism', 'menikimi', 'shahar', 'tavsif', 'xizmatlar',
                  'reyting', 'sharhlar_soni', 'sevimli', 'yaratilgan',
                  'bajarilgan_soni', 'ishlar_soni', 'javob_vaqti')

    def get_menikimi(self, obj) -> bool:
        request = self.context.get('request')
        return bool(request and request.user.is_authenticated and obj.user_id == request.user.id)

    def get_javob_vaqti(self, obj) -> int | None:
        return javob_vaqti_daqiqa(obj)


class UstaCreateSerializer(serializers.ModelSerializer):
    xizmatlar = XizmatSerializer(many=True)

    class Meta:
        model = Usta
        fields = ('id', 'shahar', 'tavsif', 'xizmatlar')

    def validate_xizmatlar(self, value):
        if not value:
            raise serializers.ValidationError("Kamida bitta xizmat ko'rsating.")
        kategoriya_idlar = [x['kategoriya'].id for x in value]
        if len(kategoriya_idlar) != len(set(kategoriya_idlar)):
            raise serializers.ValidationError("Bitta kategoriya ikki marta ko'rsatilgan.")
        return value

    def validate(self, attrs):
        user = self.context['request'].user
        if Usta.objects.filter(user=user).exists():
            raise serializers.ValidationError("Sizda allaqachon usta profili bor.")
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        xizmatlar = validated_data.pop('xizmatlar')
        usta = Usta.objects.create(user=self.context['request'].user, **validated_data)
        Xizmat.objects.bulk_create([Xizmat(usta=usta, **x) for x in xizmatlar])
        return usta


class UstaUpdateSerializer(serializers.ModelSerializer):
    """Usta o'z profilini tahrirlashi uchun. `tasdiqlangan` ataylab kiritilmagan."""

    class Meta:
        model = Usta
        fields = ('shahar', 'tavsif')


class OyStatistikaSerializer(serializers.Serializer):
    oy = serializers.CharField(help_text="YYYY-MM")
    nomi = serializers.CharField()
    arizalar = serializers.IntegerField()
    bajarildi = serializers.IntegerField()
    daromad = serializers.IntegerField()


class ShuOyStatistikaSerializer(serializers.Serializer):
    arizalar = serializers.IntegerField()
    bajarildi = serializers.IntegerField()
    daromad = serializers.IntegerField()


class DavrStatistikaSerializer(serializers.Serializer):
    oylar_soni = serializers.IntegerField()
    boshi = serializers.DateField(help_text="Davr boshlanishi (birinchi oyning 1-kuni)")
    arizalar = serializers.IntegerField()
    bajarildi = serializers.IntegerField()
    bekor = serializers.IntegerField()
    daromad = serializers.IntegerField(help_text="Davrda bajarilgan arizalarning kelishilgan narxlari, so'm")
    bajarish_foizi = serializers.IntegerField(allow_null=True)


class KategoriyaStatistikaSerializer(serializers.Serializer):
    nomi = serializers.CharField()
    soni = serializers.IntegerField()


class UstaStatistikaSerializer(serializers.Serializer):
    """Faqat hujjat (Swagger) uchun: javob services.usta_statistikasi() dan tayyor holda keladi."""

    demo = serializers.BooleanField(help_text="True — demo_data (faqat DEBUG) ma'lumotlari, haqiqiy emas")
    jami_arizalar = serializers.IntegerField()
    holatlar = serializers.DictField(child=serializers.IntegerField())
    daromad = serializers.IntegerField(help_text="Bajarilgan arizalarning kelishilgan narxlari yig'indisi, so'm")
    bajarish_foizi = serializers.IntegerField(allow_null=True)
    davr = DavrStatistikaSerializer()
    shu_oy = ShuOyStatistikaSerializer()
    oylar = OyStatistikaSerializer(many=True)
    reyting = serializers.FloatField(allow_null=True)
    sharhlar_soni = serializers.IntegerField()
    baholar = serializers.DictField(child=serializers.IntegerField())
    kategoriyalar = KategoriyaStatistikaSerializer(many=True)


# --- Portfolio ---

class IshRasmSerializer(serializers.ModelSerializer):
    rasm = serializers.SerializerMethodField()
    kichik = serializers.SerializerMethodField()

    class Meta:
        model = IshRasm
        fields = ('id', 'rasm', 'kichik')

    def get_rasm(self, obj) -> str:
        return obj.rasm.url

    def get_kichik(self, obj) -> str:
        return obj.kichik.url


class IshSerializer(serializers.ModelSerializer):
    """Usta sahifasida mijoz ko'radigan ish."""

    kategoriya = KategoriyaSerializer(read_only=True)
    rasmlar = IshRasmSerializer(many=True, read_only=True)
    tasdiqlangan = serializers.BooleanField(
        read_only=True, help_text="Ish platformadagi bajarilgan arizaga bog'langan",
    )
    sana = serializers.SerializerMethodField(help_text="Ish bajarilgan (yoki qo'shilgan) sana")

    class Meta:
        model = Ish
        fields = ('id', 'kategoriya', 'sarlavha', 'tavsif', 'narx', 'tasdiqlangan', 'sana', 'rasmlar')

    def get_sana(self, obj) -> str:
        return (obj.ariza.yangilangan if obj.ariza_id else obj.yaratilgan).isoformat()


class IshimSerializer(IshSerializer):
    """Usta o'z portfoliosini boshqarishi uchun (/ishlarim/)."""

    kategoriya_id = serializers.PrimaryKeyRelatedField(
        queryset=Kategoriya.objects.all(), source='kategoriya', write_only=True, required=False,
    )
    ariza_id = serializers.IntegerField(
        required=False, allow_null=True,
        help_text="Platformada bajarilgan arizangiz: ish \"platforma orqali bajarilgan\" belgisini oladi",
    )
    # Yaratishda rasmlar majburiy (multipart, bir nechta fayl "rasmlar" nomi bilan)
    rasmlar_fayllar = serializers.ListField(
        child=serializers.ImageField(), source='rasmlar', write_only=True, required=False,
        min_length=1, max_length=settings.PORTFOLIO_RASM_SONI,
        error_messages={
            'min_length': "Kamida bitta rasm yuklang.",
            'max_length': f"Ko'pi bilan {settings.PORTFOLIO_RASM_SONI} ta rasm yuklash mumkin.",
        },
    )

    class Meta(IshSerializer.Meta):
        fields = (*IshSerializer.Meta.fields, 'kategoriya_id', 'ariza_id', 'rasmlar_fayllar', 'yashirilgan')
        read_only_fields = ('yashirilgan',)
        extra_kwargs = {
            'narx': {'min_value': 0},
            'tavsif': {'max_length': 1000},
        }

    def to_internal_value(self, data):
        # multipart'da fayllar "rasmlar" nomi bilan keladi (arizadagi kabi)
        if hasattr(data, 'getlist'):
            # QueryDict.copy() fayllarni deepcopy qiladi (sekin va xavfli), shuning uchun oddiy dict yasaymiz
            toza = {k: data.get(k) for k in data.keys() if k != 'rasmlar'}
            if 'rasmlar' in data:
                toza['rasmlar_fayllar'] = data.getlist('rasmlar')
            data = toza
        return super().to_internal_value(data)

    def validate_rasmlar_fayllar(self, rasmlar):
        chegara = settings.ARIZA_RASM_HAJMI_MB
        for rasm in rasmlar:
            if rasm.size > chegara * 1024 * 1024:
                raise serializers.ValidationError(f"«{rasm.name}» juda katta: har bir rasm {chegara} MB dan oshmasin.")
        return rasmlar

    def validate(self, attrs):
        from apps.arizalar.models import Ariza

        usta = self.context['request'].user.usta_profil
        yaratish = self.instance is None

        if yaratish and not attrs.get('rasmlar'):
            raise serializers.ValidationError({'rasmlar': "Kamida bitta rasm yuklang."})
        if not yaratish:
            attrs.pop('rasmlar', None)  # tahrirlashda rasmlar alohida endpoint orqali qo'shiladi

        if 'ariza_id' in attrs:
            ariza_id = attrs.pop('ariza_id')
            if ariza_id is None:
                attrs['ariza'] = None
            else:
                ariza = Ariza.objects.filter(pk=ariza_id, usta=usta, status=Ariza.Status.BAJARILDI).first()
                if ariza is None:
                    raise serializers.ValidationError({'ariza_id': "Faqat o'zingiz bajargan arizani tanlash mumkin."})
                band = Ish.objects.filter(ariza=ariza)
                if self.instance is not None:
                    band = band.exclude(pk=self.instance.pk)
                if band.exists():
                    raise serializers.ValidationError({'ariza_id': "Bu ariza boshqa ishga bog'langan."})
                attrs['ariza'] = ariza
                # Ish turi arizadan olinadi; narx berilmagan bo'lsa — platformada kelishilgan narx
                attrs['kategoriya'] = ariza.kategoriya
                if attrs.get('narx') is None and (yaratish or self.instance.narx is None):
                    attrs['narx'] = ariza.kelishilgan_narx

        kategoriya = attrs.get('kategoriya')
        if yaratish and kategoriya is None:
            raise serializers.ValidationError({'kategoriya_id': "Ish turini tanlang."})
        ozgardi = kategoriya is not None and (yaratish or kategoriya != self.instance.kategoriya)
        if ozgardi and not attrs.get('ariza') and not usta.xizmatlar.filter(kategoriya=kategoriya).exists():
            raise serializers.ValidationError({'kategoriya_id': "Faqat o'z xizmatlaringizdan birini tanlang."})
        return attrs


class TartibSerializer(serializers.Serializer):
    idlar = serializers.ListField(child=serializers.IntegerField(), allow_empty=False)


class BogLanadiganArizaSerializer(serializers.Serializer):
    """Portfolioga bog'lash mumkin bo'lgan bajarilgan ariza (tanlash ro'yxati uchun)."""

    id = serializers.IntegerField()
    kategoriya = KategoriyaSerializer()
    tavsif = serializers.CharField()
    kelishilgan_narx = serializers.DecimalField(max_digits=12, decimal_places=2, allow_null=True)
    sana = serializers.DateTimeField(source='yangilangan')
