from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import User
from .serializers import TelegramBindSerializer, UserRegisterSerializer


class UserRegisterAPIView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer
    permission_classes = [AllowAny]


class TelegramBindAPIView(APIView):
    """Ручное описание нестандартного APIView для drf-yasg."""

    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="Привязка Telegram Chat ID",
        operation_description="Сохраняет Chat ID текущего пользователя для рассылки напоминаний.",
        request_body=TelegramBindSerializer,
        responses={
            200: openapi.Response("Chat ID успешно обновлен"),
            400: openapi.Response("Ошибка валидации"),
        },
    )
    def post(self, request):
        serializer = TelegramBindSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        request.user.tg_chat_id = serializer.validated_data["tg_chat_id"]
        request.user.save(update_fields=["tg_chat_id"])
        return Response(
            {"detail": "Telegram Chat ID успешно привязан."},
            status=status.HTTP_200_OK,
        )
