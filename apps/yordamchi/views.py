"""AI asboblarining HTTP ko'rinishi: MCP server va boshqa AI mijozlari uchun.

Telegram bot asboblarni (asboblar.py) to'g'ridan-to'g'ri chaqiradi. Tashqi AI mijozlar (masalan, MCP server)
esa bazaga kira olmaydi, shuning uchun aynan o'sha funksiyalar shu yerda API orqali ochiladi. Mantiq bitta
joyda qoladi: qidiruv tartibi, telefon raqamni yashirish va boshqa maxfiylik qoidalari ikkalasida ham bir xil.

Endpoint'lar ommaviy (faqat o'qish), umumiy anon/user cheklovlari ostida ishlaydi.
"""
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from . import asboblar


class QidiruvParametrlari(serializers.Serializer):
    kategoriya = serializers.CharField(max_length=100, help_text="Kategoriya slug'i yoki nomi, masalan 'santexnik'")
    shahar = serializers.CharField(max_length=100, required=False, allow_blank=True)
    narx_max = serializers.IntegerField(min_value=1, required=False, help_text="So'mda eng yuqori boshlang'ich narx")
    saralash = serializers.ChoiceField(choices=['reyting', 'arzon', 'tajriba'], default='reyting')


class _AsbobView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []  # ommaviy ma'lumot: token tekshirish shart emas


@extend_schema(
    parameters=[QidiruvParametrlari],
    responses={200: OpenApiTypes.OBJECT},
    summary="AI uchun ustalar qidiruvi",
    description="Tasdiqlangan ustalardan eng mos 5 tasi. Telefon raqamlar hech qachon qaytarilmaydi.",
)
class UstalarniQidirView(_AsbobView):
    def get(self, request):
        parametr = QidiruvParametrlari(data=request.query_params)
        parametr.is_valid(raise_exception=True)
        natija = asboblar.ustalarni_qidir(**{k: v for k, v in parametr.validated_data.items() if v not in ('', None)})
        return Response(natija, status=status.HTTP_404_NOT_FOUND if 'xato' in natija else status.HTTP_200_OK)


@extend_schema(
    responses={200: OpenApiTypes.OBJECT},
    summary="AI uchun usta haqida batafsil",
    description="Xizmatlar va narxlar, tavsif, oxirgi sharhlar. Telefon raqamlar yashiriladi.",
)
class UstaHaqidaView(_AsbobView):
    def get(self, request, usta_id: int):
        natija = asboblar.usta_haqida(usta_id)
        return Response(natija, status=status.HTTP_404_NOT_FOUND if 'xato' in natija else status.HTTP_200_OK)
