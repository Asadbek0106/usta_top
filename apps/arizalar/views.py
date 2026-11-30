from django.db.models import Prefetch, Q
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.core.throttling import SohaCheklov

from . import services
from .filters import ArizaFilter
from .models import Ariza, ArizaTarixi
from .permissions import IsArizaMijozi, IsArizaUstasi
from .serializers import (
    ArizaCreateSerializer,
    ArizaSerializer,
    ArizaUpdateSerializer,
    EslatmaSerializer,
    NarxRadSerializer,
    NarxRozilikSerializer,
    NarxTaklifSerializer,
    SharhJavobSerializer,
    SharhSerializer,
)


class ArizaViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [IsAuthenticated]
    http_method_names = ['get', 'post', 'patch']  # PUT va DELETE yo'q
    # Ariza rasmlar bilan multipart/form-data ko'rinishida yuboriladi, qolgan amallar JSON
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = ArizaFilter
    ordering_fields = ['yaratilgan', 'yangilangan']
    ordering = ['-yaratilgan']

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Ariza.objects.none()
        user = self.request.user
        return (
            Ariza.objects
            .filter(Q(mijoz=user) | Q(usta__user=user))
            .select_related('mijoz', 'usta__user', 'kategoriya', 'sharh')
            .prefetch_related(
                Prefetch('tarix', queryset=ArizaTarixi.objects.select_related('kim')),
                'rasmlar',
            )
        )

    def get_throttles(self):
        # Spamdan himoya: yangi ariza yuborish alohida, qattiqroq cheklangan
        if self.action == 'create':
            self.throttle_scope = 'ariza'
            return [*super().get_throttles(), SohaCheklov()]
        return super().get_throttles()

    def get_permissions(self):
        if self.action == 'partial_update':
            return [IsAuthenticated(), IsArizaMijozi()]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action == 'create':
            return ArizaCreateSerializer
        if self.action == 'partial_update':
            return ArizaUpdateSerializer
        return ArizaSerializer

    def _javob(self, ariza, status_code=status.HTTP_200_OK):
        ariza = self.get_queryset().get(pk=ariza.pk)
        return Response(ArizaSerializer(ariza, context=self.get_serializer_context()).data, status=status_code)

    @extend_schema(responses={201: ArizaSerializer})
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ariza = serializer.save()
        return self._javob(ariza, status.HTTP_201_CREATED)

    @extend_schema(request=ArizaUpdateSerializer, responses=ArizaSerializer)
    def partial_update(self, request, *args, **kwargs):
        ariza = self.get_object()
        serializer = self.get_serializer(ariza, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self._javob(ariza)

    @extend_schema(request=NarxTaklifSerializer, responses=ArizaSerializer)
    @action(detail=True, methods=['post'], url_path='narx-taklif',
            permission_classes=[IsAuthenticated, IsArizaUstasi])
    def narx_taklif(self, request, pk=None):
        """Usta rasmlar va tavsifni ko'rib narx taklif qiladi (mijoz javob bermaguncha narxni o'zgartirishi mumkin)."""
        ariza = self.get_object()
        serializer = NarxTaklifSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ariza = services.narx_taklif_qilish(ariza, kim=request.user, **serializer.validated_data)
        return self._javob(ariza)

    @extend_schema(request=NarxRozilikSerializer, responses=ArizaSerializer)
    @action(detail=True, methods=['post'], url_path='narx-rozi',
            permission_classes=[IsAuthenticated, IsArizaMijozi])
    def narx_rozi(self, request, pk=None):
        """Mijoz taklif qilingan narxga rozi: narx kelishiladi, ariza "Qabul qilindi" holatiga o'tadi."""
        ariza = self.get_object()
        serializer = NarxRozilikSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ariza = services.narxga_rozilik(ariza, kim=request.user, kutilgan_narx=serializer.validated_data.get('narx'))
        return self._javob(ariza)

    @extend_schema(request=NarxRadSerializer, responses=ArizaSerializer)
    @action(detail=True, methods=['post'], url_path='narx-rad',
            permission_classes=[IsAuthenticated, IsArizaMijozi])
    def narx_rad(self, request, pk=None):
        """Mijoz narxga rozi emas: ariza "Yangi" holatiga qaytadi, usta boshqa narx taklif qilishi mumkin."""
        ariza = self.get_object()
        serializer = NarxRadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ariza = services.narxni_rad_etish(ariza, kim=request.user, **serializer.validated_data)
        return self._javob(ariza)

    @extend_schema(request=None, responses=ArizaSerializer)
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsArizaUstasi])
    def bajarildi(self, request, pk=None):
        ariza = services.bajarildi_deb_belgilash(self.get_object(), kim=request.user)
        return self._javob(ariza)

    @extend_schema(request=EslatmaSerializer, responses=ArizaSerializer)
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsArizaUstasi])
    def eslatma(self, request, pk=None):
        """Usta arizaga o'zi uchun ichki eslatma yozadi (mijoz ko'rmaydi). Bo'sh matn eslatmani o'chiradi."""
        serializer = EslatmaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ariza = services.eslatma_yozish(self.get_object(), kim=request.user, **serializer.validated_data)
        return self._javob(ariza)

    @extend_schema(request=None, responses=ArizaSerializer)
    @action(detail=True, methods=['post'])
    def bekor(self, request, pk=None):
        # get_queryset faqat mijoz yoki ustaning arizalarini qaytaradi,
        # shuning uchun bekor qilishni faqat shu ikkisi qila oladi.
        ariza = services.bekor_qilish(self.get_object(), kim=request.user)
        return self._javob(ariza)

    @extend_schema(request=SharhSerializer, responses={201: SharhSerializer})
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsArizaMijozi])
    def sharh(self, request, pk=None):
        ariza = self.get_object()
        serializer = SharhSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        sharh = services.sharh_qoldirish(ariza, **serializer.validated_data)
        return Response(SharhSerializer(sharh).data, status=status.HTTP_201_CREATED)

    @extend_schema(request=SharhJavobSerializer, responses=SharhSerializer)
    @action(detail=True, methods=['post'], url_path='sharh/javob',
            permission_classes=[IsAuthenticated, IsArizaUstasi])
    def sharh_javob(self, request, pk=None):
        """Usta sharhga ochiq javob yozadi. Qayta yuborilsa, javob yangilanadi."""
        ariza = self.get_object()
        serializer = SharhJavobSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        sharh = services.sharhga_javob(ariza, matn=serializer.validated_data['matn'])
        return Response(SharhSerializer(sharh).data)
