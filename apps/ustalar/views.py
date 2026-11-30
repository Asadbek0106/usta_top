from django.db.models import Exists, OuterRef, Prefetch, Subquery
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.filters import SearchFilter
from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
    IsAuthenticatedOrReadOnly,
)
from rest_framework.response import Response

from apps.arizalar.models import Sharh
from apps.arizalar.serializers import SharhSerializer
from apps.core.exceptions import BiznesXatosi
from apps.core.filters import NullsLastOrderingFilter

from . import portfolio
from .filters import UstaFilter
from .models import Ish, Kategoriya, Sevimli, Shahar, Usta, Xizmat
from .permissions import IsUsta
from .serializers import (
    BogLanadiganArizaSerializer,
    IshimSerializer,
    IshSerializer,
    KategoriyaSerializer,
    ShaharSerializer,
    TartibSerializer,
    UstaCreateSerializer,
    UstaDetailSerializer,
    UstaListSerializer,
    UstaStatistikaSerializer,
    UstaUpdateSerializer,
    XizmatimSerializer,
)
from .services import usta_statistikasi

STATISTIKA_DAVRLARI = (3, 6, 12)


class ShaharViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Shahar.objects.all()
    serializer_class = ShaharSerializer
    permission_classes = [AllowAny]
    pagination_class = None  # ma'lumotnoma kichik, hammasi birdaniga qaytadi


class KategoriyaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Kategoriya.objects.filter(faol=True)
    serializer_class = KategoriyaSerializer
    permission_classes = [AllowAny]
    pagination_class = None


class UstaViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, NullsLastOrderingFilter]
    filterset_class = UstaFilter
    search_fields = ['user__first_name', 'user__last_name', 'tavsif']
    ordering_fields = ['reyting', 'sharhlar_soni', 'yaratilgan', 'eng_arzon', 'tajriba_yil']
    ordering = ['-reyting']

    def get_queryset(self):
        qs = Usta.objects.faol().reyting_bilan().narx_bilan().ishonch_bilan().select_related('user', 'shahar')
        user = self.request.user
        if user.is_authenticated:
            qs = qs.annotate(sevimli=Exists(Sevimli.objects.filter(usta=OuterRef('pk'), user=user)))
        if self.action == 'retrieve':
            return qs.prefetch_related('xizmatlar__kategoriya')
        # Katalog kartochkasidagi 3 ta kichik rasm uchun: sahifadagi barcha ustalarning ishlari 2 ta so'rovda
        ishlar = Prefetch(
            'ishlar', queryset=Ish.objects.korinadigan().prefetch_related('rasmlar'), to_attr='korinadigan_ishlar',
        )
        return qs.prefetch_related('kategoriyalar', ishlar)

    def get_serializer_class(self):
        if self.action == 'create':
            return UstaCreateSerializer
        if self.action == 'retrieve':
            return UstaDetailSerializer
        return UstaListSerializer

    @extend_schema(responses=SharhSerializer(many=True), filters=False)
    @action(detail=True, methods=['get'])
    def sharhlar(self, request, pk=None):
        usta = self.get_object()
        sharhlar = (Sharh.objects.filter(ariza__usta=usta)
                    .select_related('ariza__mijoz', 'ariza__kategoriya').order_by('-yaratilgan'))
        sahifa = self.paginate_queryset(sharhlar)
        return self.get_paginated_response(SharhSerializer(sahifa, many=True).data)

    @extend_schema(responses=IshSerializer(many=True), filters=False)
    @action(detail=True, methods=['get'], pagination_class=None)
    def ishlar(self, request, pk=None):
        """Ustaning portfoliosi: bajargan ishlari rasmlari bilan (usta belgilagan tartibda)."""
        usta = self.get_object()
        ishlar = usta.ishlar.korinadigan().select_related('kategoriya', 'ariza').prefetch_related('rasmlar')
        return Response(IshSerializer(ishlar, many=True).data)

    @extend_schema(request=None, responses={200: None, 201: None})
    @action(detail=True, methods=['post', 'delete'], permission_classes=[IsAuthenticated])
    def sevimli(self, request, pk=None):
        """Ustani sevimlilarga qo'shish (POST) yoki olib tashlash (DELETE)."""
        usta = self.get_object()
        if request.method == 'DELETE':
            Sevimli.objects.filter(user=request.user, usta=usta).delete()
            return Response({'sevimli': False})
        if usta.user_id == request.user.id:
            raise BiznesXatosi("O'zingizni sevimlilarga qo'sha olmaysiz.", code='oziga_sevimli')
        _, yaratildi = Sevimli.objects.get_or_create(user=request.user, usta=usta)
        return Response({'sevimli': True}, status=status.HTTP_201_CREATED if yaratildi else status.HTTP_200_OK)

    @extend_schema(responses=UstaListSerializer(many=True))
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated], filter_backends=[])
    def sevimlilar(self, request):
        """Foydalanuvchi saqlab qo'ygan ustalar: oxirgi qo'shilgani birinchi."""
        saqlangan = Sevimli.objects.filter(usta=OuterRef('pk'), user=request.user).values('yaratilgan')[:1]
        qs = (
            self.get_queryset()
            .annotate(saqlangan=Subquery(saqlangan))
            .filter(saqlangan__isnull=False)
            .order_by('-saqlangan', '-pk')
        )
        sahifa = self.paginate_queryset(qs)
        return self.get_paginated_response(UstaListSerializer(sahifa, many=True).data)

    @extend_schema(responses=UstaStatistikaSerializer, parameters=[
        OpenApiParameter('oylar', int, enum=list(STATISTIKA_DAVRLARI), description="Davr, oy (sukut 6)"),
    ])
    @action(detail=False, methods=['get'], url_path='men/statistika', permission_classes=[IsUsta])
    def statistika(self, request):
        """Ustaning shaxsiy statistikasi: arizalar, daromad, oylar kesimida va baholar.

        `?oylar=3|6|12` — davr (sukut 6). `davr` bloki va `oylar` grafigi shu davrga tegishli.
        """
        try:
            oylar = int(request.query_params.get('oylar', 6))
        except ValueError:
            oylar = 0
        if oylar not in STATISTIKA_DAVRLARI:
            davrlar = ', '.join(map(str, STATISTIKA_DAVRLARI))
            raise ValidationError({'oylar': f"Davr {davrlar} oydan biri bo'lishi kerak."})
        return Response(usta_statistikasi(request.user.usta_profil, oylar_soni=oylar))

    @extend_schema(methods=['GET'], responses=UstaDetailSerializer)
    @extend_schema(methods=['PATCH'], request=UstaUpdateSerializer, responses=UstaDetailSerializer)
    @action(detail=False, methods=['get', 'patch'], permission_classes=[IsUsta])
    def men(self, request):
        """Ustaning o'z profili: ko'rish (GET) va tahrirlash (PATCH)."""
        usta = request.user.usta_profil
        if request.method == 'PATCH':
            serializer = UstaUpdateSerializer(usta, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()

        usta = (
            Usta.objects.reyting_bilan().ishonch_bilan()
            .select_related('user', 'shahar')
            .prefetch_related('xizmatlar__kategoriya')
            .get(pk=usta.pk)
        )
        return Response(UstaDetailSerializer(usta, context={'request': request}).data)


class XizmatimViewSet(viewsets.ModelViewSet):
    """Usta o'z xizmatlarini (kategoriya, narx, tajriba) boshqaradi."""

    serializer_class = XizmatimSerializer
    permission_classes = [IsAuthenticated, IsUsta]
    pagination_class = None  # ustaning xizmatlari soni kategoriyalar sonidan oshmaydi
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Xizmat.objects.none()
        return Xizmat.objects.filter(usta__user=self.request.user).select_related('kategoriya')

    def perform_create(self, serializer):
        serializer.save(usta=self.request.user.usta_profil)

    def perform_destroy(self, instance):
        if instance.usta.xizmatlar.count() <= 1:
            raise BiznesXatosi("Ustada kamida bitta xizmat qolishi kerak.", code='oxirgi_xizmat')
        instance.delete()


class IshimViewSet(viewsets.ModelViewSet):
    """Usta o'z portfoliosini boshqaradi: ish qo'shish (rasmlar bilan), tahrirlash, o'chirish, tartiblash."""

    serializer_class = IshimSerializer
    permission_classes = [IsAuthenticated, IsUsta]
    pagination_class = None  # bitta ustada PORTFOLIO_ISH_SONI tadan ko'p ish bo'lmaydi
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Ish.objects.none()
        return (
            Ish.objects.filter(usta__user=self.request.user)
            .select_related('kategoriya', 'ariza')
            .prefetch_related('rasmlar')
        )

    def perform_create(self, serializer):
        malumot = dict(serializer.validated_data)
        rasmlar = malumot.pop('rasmlar')
        serializer.instance = portfolio.ish_yaratish(self.request.user.usta_profil, rasmlar=rasmlar, **malumot)

    @extend_schema(request={'multipart/form-data': {'type': 'object', 'properties': {
        'rasmlar': {'type': 'array', 'items': {'type': 'string', 'format': 'binary'}},
    }}}, responses=IshimSerializer)
    @action(detail=True, methods=['post'], url_path='rasmlar')
    def rasm_qoshish(self, request, pk=None):
        """Ishga yana rasm qo'shish."""
        ish = self.get_object()
        serializer = IshimSerializer(ish, data=request.data, partial=True, context={'request': request})
        fayllar = request.FILES.getlist('rasmlar')
        if not fayllar:
            raise BiznesXatosi("Kamida bitta rasm tanlang.", code='rasm_yoq')
        maydon = IshimSerializer().fields['rasmlar_fayllar']
        tekshirilgan = serializer.validate_rasmlar_fayllar(maydon.run_validation(fayllar))
        portfolio.rasm_qoshish(ish, tekshirilgan)
        return Response(IshimSerializer(self.get_queryset().get(pk=ish.pk), context={'request': request}).data)

    @extend_schema(request=None, responses=IshimSerializer)
    @action(detail=True, methods=['delete'], url_path=r'rasmlar/(?P<rasm_id>\d+)')
    def rasm_ochirish(self, request, pk=None, rasm_id=None):
        """Ishdan bitta rasmni o'chirish (kamida bittasi qoladi)."""
        ish = self.get_object()
        portfolio.rasm_ochirish(ish, int(rasm_id))
        return Response(IshimSerializer(self.get_queryset().get(pk=ish.pk), context={'request': request}).data)

    @extend_schema(request=TartibSerializer, responses=IshimSerializer(many=True))
    @action(detail=False, methods=['post'])
    def tartib(self, request):
        """Ishlar tartibini saqlash: usta sahifasida shu tartibda chiqadi."""
        serializer = TartibSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        portfolio.tartiblash(request.user.usta_profil, serializer.validated_data['idlar'])
        return Response(IshimSerializer(self.get_queryset(), many=True, context={'request': request}).data)

    @extend_schema(responses=BogLanadiganArizaSerializer(many=True))
    @action(detail=False, methods=['get'])
    def arizalar(self, request):
        """Portfolioga bog'lash mumkin bo'lgan bajarilgan arizalar (hali boshqa ishga bog'lanmagan)."""
        from apps.arizalar.models import Ariza

        arizalar = (
            Ariza.objects.filter(usta__user=request.user, status=Ariza.Status.BAJARILDI, portfolio_ishi__isnull=True)
            .select_related('kategoriya')
            .order_by('-yangilangan')[:50]
        )
        return Response(BogLanadiganArizaSerializer(arizalar, many=True).data)
