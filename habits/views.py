from drf_yasg.utils import swagger_auto_schema
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Habit
from .paginators import HabitPagination
from .permissions import IsOwner
from .serializers import HabitSerializer


class HabitListCreateAPIView(generics.ListCreateAPIView):
    """Список привычек текущего пользователя с пагинацией и создание новой привычки."""

    serializer_class = HabitSerializer
    pagination_class = HabitPagination
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class PublicHabitListAPIView(generics.ListAPIView):
    """Список публичных привычек (только для чтения)."""

    serializer_class = HabitSerializer
    pagination_class = HabitPagination
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="Список публичных привычек",
        operation_description="Возвращает список всех привычек с флагом is_public=True (по 5 на страницу).",
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        return Habit.objects.filter(is_public=True)


class HabitRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """Просмотр, редактирование и удаление конкретной привычки владельцем."""

    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated, IsOwner]

    def get_queryset(self):
        return Habit.objects.all()
