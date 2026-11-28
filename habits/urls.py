from django.urls import path

from .views import (
    HabitListCreateAPIView,
    HabitRetrieveUpdateDestroyAPIView,
    PublicHabitListAPIView,
)

app_name = "habits"

urlpatterns = [
    path("habits/", HabitListCreateAPIView.as_view(), name="habit_list_create"),
    path("habits/public/", PublicHabitListAPIView.as_view(), name="public_habit_list"),
    path("habits/<int:pk>/", HabitRetrieveUpdateDestroyAPIView.as_view(), name="habit_detail"),
]
