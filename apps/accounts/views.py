import hmac
import logging

from django.conf import settings
from django.db import transaction
from drf_spectacular.utils import extend_schema, extend_schema_view, inline_serializer
from rest_framework import generics, serializers, status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenBlacklistView, TokenObtainPairView, TokenRefreshView

from apps.core.throttling import SohaCheklov, TelefonCheklov

from .cookie import cookiedagi_refresh, refresh_cookie_ochir, refresh_cookie_qoy
from .models import TelefonTasdiq
from .serializers import (
    LoginSerializer,
    ParolOzgartirishSerializer,
    ParolTiklashSerializer,
    RegisterSerializer,
    UserSerializer,
)
from .telegram import update_ni_qayta_ishla, webhook_maxfiy_kalit

logger = logging.getLogger(__name__)


def sessiyalarni_yop(user):
    """Foydalanuvchining barcha refresh tokenlarini qora ro'yxatga qo'shadi (bitta so'rovda).

    Access token muddati qisqa (30 daqiqa): u o'zi eskiradi, refresh orqali yangisini olib bo'lmaydi.
    """
    ochiq_tokenlar = OutstandingToken.objects.filter(user=user, blacklistedtoken__isnull=True)
    BlacklistedToken.objects.bulk_create(
        [BlacklistedToken(token=token) for token in ochiq_tokenlar], ignore_conflicts=True,
    )


def tokenlar(user):
    refresh = RefreshToken.for_user(user)
    return {'access': str(refresh.access_token), 'refresh': str(refresh)}


@extend_schema_view(
    post=extend_schema(
        responses={
            201: inline_serializer(
                name='RegisterJavob',
                fields={
                    'user': UserSerializer(),
                    'tokens': inline_serializer(
                        name='Tokenlar',
                        fields={'access': serializers.CharField(), 'refresh': serializers.CharField()},
                    ),
                },
            ),
        },
    ),
)
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [SohaCheklov]
    throttle_scope = 'auth'

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        tokens = tokenlar(user)
        javob = Response({'user': UserSerializer(user).data, 'tokens': tokens}, status=status.HTTP_201_CREATED)
        return refresh_cookie_qoy(javob, tokens['refresh'])


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer
    # IP bo'yicha (daqiqasiga 5) va telefon raqam bo'yicha (soatiga 10) — ikkalasi ham
    throttle_classes = [SohaCheklov, TelefonCheklov]
    throttle_scope = 'auth'

    def post(self, request, *args, **kwargs):
        javob = super().post(request, *args, **kwargs)
        if javob.status_code == status.HTTP_200_OK:
            refresh_cookie_qoy(javob, javob.data['refresh'])
        return javob


def _sessiya_tugagan():
    """Cookie yo'q, eskirgan yoki qora ro'yxatda: 401 va brauzerdagi keraksiz cookie o'chiriladi."""
    return refresh_cookie_ochir(Response(
        {'detail': "Sessiya tugagan. Qaytadan kiring.", 'code': 'token_not_valid'},
        status=status.HTTP_401_UNAUTHORIZED,
    ))


@extend_schema(description=(
    "Access tokenni yangilash. Brauzer refresh tokenni body'da yubormaydi: u HttpOnly cookie'dan olinadi, "
    "yangi refresh esa javob body'sida emas, cookie'da qaytadi. Boshqa mijozlar (MCP server) refresh'ni "
    "avvalgidek body'da yuboradi va body'da oladi."
))
class RefreshView(TokenRefreshView):
    def post(self, request, *args, **kwargs):
        if request.data.get('refresh'):
            javob = super().post(request, *args, **kwargs)
            # Yangi refresh cookie'ga ham yoziladi: eski frontend (refresh localStorage'da) birinchi yangilanishda
            # cookie'ga o'tadi. MCP server kabi mijozlar cookie'ni e'tiborsiz qoldiradi.
            if javob.status_code == status.HTTP_200_OK and 'refresh' in javob.data:
                refresh_cookie_qoy(javob, javob.data['refresh'])
            return javob

        token = cookiedagi_refresh(request)
        if not token:
            return _sessiya_tugagan()
        serializer = self.get_serializer(data={'refresh': token})
        try:
            serializer.is_valid(raise_exception=True)
        except (TokenError, AuthenticationFailed):
            return _sessiya_tugagan()
        malumot = dict(serializer.validated_data)
        yangi_refresh = malumot.pop('refresh', None)  # ROTATE_REFRESH_TOKENS: har safar yangisi beriladi
        javob = Response(malumot, status=status.HTTP_200_OK)
        return refresh_cookie_qoy(javob, yangi_refresh) if yangi_refresh else javob


class LogoutView(TokenBlacklistView):
    """Chiqish: refresh token qora ro'yxatga qo'shiladi, brauzerdagi cookie o'chiriladi."""

    def post(self, request, *args, **kwargs):
        if request.data.get('refresh'):
            javob = super().post(request, *args, **kwargs)
            return refresh_cookie_ochir(javob)

        token = cookiedagi_refresh(request)
        if token:
            serializer = self.get_serializer(data={'refresh': token})
            try:
                serializer.is_valid(raise_exception=True)
            except (TokenError, AuthenticationFailed):
                pass  # allaqachon eskirgan yoki qora ro'yxatda: chiqish baribir muvaffaqiyatli
        return refresh_cookie_ochir(Response({}, status=status.HTTP_200_OK))


class ParolTiklashView(APIView):
    """Unutilgan parolni tiklash: Telegram botga raqam yuboriladi, bot bergan kod bilan yangi parol o'rnatiladi."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [SohaCheklov]
    throttle_scope = 'auth'

    @extend_schema(
        request=ParolTiklashSerializer,
        responses=inline_serializer(name='ParolTiklashJavob', fields={'detail': serializers.CharField()}),
    )
    def post(self, request):
        if not settings.TELEGRAM_BOT_TOKEN:
            return Response(
                {'detail': "Parolni tiklash hozircha ishlamaydi: Telegram bot sozlanmagan."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        serializer = ParolTiklashSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        with transaction.atomic():
            user.set_password(serializer.validated_data['password'])
            user.save(update_fields=['password'])
            TelefonTasdiq.objects.filter(pk=serializer.validated_data['tasdiq'].pk).update(ishlatilgan=True)
            # Parol o'g'irlangan bo'lishi mumkin: boshqa qurilmalardagi barcha sessiyalar yopiladi
            sessiyalarni_yop(user)
        return Response({'detail': "Parol yangilandi. Endi yangi parol bilan kiring."})


class ParolOzgartirishView(APIView):
    """Tizimga kirgan foydalanuvchi parolini o'zgartiradi (eski parolni bilishi shart).

    Boshqa qurilmalardagi sessiyalar yopiladi, shu qurilma uchun esa yangi tokenlar qaytariladi.
    """

    permission_classes = [IsAuthenticated]
    throttle_classes = [SohaCheklov]
    throttle_scope = 'auth'  # eski parolni terib topishdan himoya

    @extend_schema(
        request=ParolOzgartirishSerializer,
        responses=inline_serializer(
            name='ParolOzgartirishJavob',
            fields={
                'detail': serializers.CharField(),
                'tokens': inline_serializer(
                    name='YangiTokenlar',
                    fields={'access': serializers.CharField(), 'refresh': serializers.CharField()},
                ),
            },
        ),
    )
    def post(self, request):
        serializer = ParolOzgartirishSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = request.user
        with transaction.atomic():
            user.set_password(serializer.validated_data['password'])
            user.save(update_fields=['password'])
            sessiyalarni_yop(user)
        tokens = tokenlar(user)
        return refresh_cookie_qoy(Response({'detail': "Parol o'zgartirildi.", 'tokens': tokens}), tokens['refresh'])


class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class TelegramSozlamaView(APIView):
    """Frontend uchun: ro'yxatdan o'tishda kod kerakmi va qaysi botga yo'naltirish kerak."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(responses=inline_serializer(
        name='TelegramSozlama',
        fields={
            'tasdiqlash_kerak': serializers.BooleanField(),
            'bot': serializers.CharField(allow_null=True),
            'havola': serializers.CharField(allow_null=True),
        },
    ))
    def get(self, request):
        bot = settings.TELEGRAM_BOT_USERNAME or None
        return Response({
            'tasdiqlash_kerak': settings.TELEFON_TASDIQLASH,
            'bot': bot,
            'havola': f'https://t.me/{bot}' if bot else None,
        })


@extend_schema(exclude=True)
class TelegramWebhookView(APIView):
    """Telegram bot xabarlarini shu manzilga yuboradi (setWebhook). Faqat Telegram uchun."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = []

    def post(self, request):
        if not settings.TELEGRAM_BOT_TOKEN:
            return Response(status=status.HTTP_404_NOT_FOUND)
        kalit = request.headers.get('X-Telegram-Bot-Api-Secret-Token', '')
        if not hmac.compare_digest(kalit, webhook_maxfiy_kalit()):
            return Response(status=status.HTTP_403_FORBIDDEN)
        try:
            update_ni_qayta_ishla(request.data)
        except Exception:
            # Telegram xato javob olsa, shu update'ni qayta-qayta yuboraveradi — shuning uchun doim 200
            logger.exception('Telegram update qayta ishlanmadi')
        return Response({'ok': True})
