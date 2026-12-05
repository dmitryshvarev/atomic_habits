from datetime import datetime, time
from unittest.mock import patch

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from habits.models import Habit
from habits.tasks import send_habit_reminders
from users.models import User


class HabitAPITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="owner@example.com", password="testpassword123", tg_chat_id="123456789"
        )
        self.other_user = User.objects.create_user(email="other@example.com", password="testpassword123")
        self.client.force_authenticate(user=self.user)

        self.pleasant_habit = Habit.objects.create(
            user=self.user,
            place="Дома",
            time=time(20, 0),
            action="Принять ванну с пеной",
            is_pleasant=True,
            duration=120,
            is_public=False,
        )
        self.useful_habit = Habit.objects.create(
            user=self.user,
            place="Парк",
            time=time(19, 0),
            action="Прогуляться 2 минуты",
            is_pleasant=False,
            related_habit=self.pleasant_habit,
            periodicity=1,
            duration=120,
            is_public=True,
        )

    def test_create_valid_habit_with_reward(self):
        url = reverse("habits:habit_list_create")
        data = {
            "place": "Кухня",
            "time": "08:30:00",
            "action": "Выпить стакан воды",
            "reward": "Съесть кусочек шоколада",
            "duration": 60,
            "periodicity": 1,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Habit.objects.count(), 3)

    def test_validator_reward_and_related_habit_together(self):
        url = reverse("habits:habit_list_create")
        data = {
            "place": "Офис",
            "time": "12:00:00",
            "action": "Сделать разминку",
            "reward": "Кофе",
            "related_habit": self.pleasant_habit.id,
            "duration": 90,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validator_duration_exceeds_120_seconds(self):
        url = reverse("habits:habit_list_create")
        data = {
            "place": "Спортзал",
            "time": "18:00:00",
            "action": "Бег",
            "reward": "Смузи",
            "duration": 150,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validator_related_habit_must_be_pleasant(self):
        url = reverse("habits:habit_list_create")
        data = {
            "place": "Дом",
            "time": "21:00:00",
            "action": "Читать книгу",
            "related_habit": self.useful_habit.id,
            "duration": 100,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validator_pleasant_habit_cannot_have_reward(self):
        url = reverse("habits:habit_list_create")
        data = {
            "place": "Диван",
            "time": "22:00:00",
            "action": "Посмотреть сериал",
            "is_pleasant": True,
            "reward": "Чай",
            "duration": 120,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validator_periodicity_more_than_7_days(self):
        url = reverse("habits:habit_list_create")
        data = {
            "place": "Дом",
            "time": "10:00:00",
            "action": "Полить цветы",
            "reward": "Отдых",
            "duration": 60,
            "periodicity": 8,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_permissions_other_user_cannot_update_or_delete(self):
        self.client.force_authenticate(user=self.other_user)
        url = reverse("habits:habit_detail", args=[self.useful_habit.id])

        patch_response = self.client.patch(url, {"action": "Взлом"}, format="json")
        self.assertEqual(patch_response.status_code, status.HTTP_403_FORBIDDEN)

        delete_response = self.client.delete(url)
        self.assertEqual(delete_response.status_code, status.HTTP_403_FORBIDDEN)

    def test_public_habits_list(self):
        self.client.force_authenticate(user=self.other_user)
        url = reverse("habits:public_habit_list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_pagination_5_items_per_page(self):
        for i in range(6):
            Habit.objects.create(
                user=self.user,
                place="Дом",
                time=time(10, i),
                action=f"Действие {i}",
                reward="Награда",
                duration=30,
            )
        url = reverse("habits:habit_list_create")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 5)
        self.assertIsNotNone(response.data["next"])

    @patch("habits.tasks.send_telegram_message")
    @patch("habits.tasks.timezone.now")
    def test_celery_telegram_reminder(self, mock_now, mock_send):
        mock_send.return_value = True
        fake_now = timezone.make_aware(datetime(2026, 11, 28, 19, 0, 0))
        mock_now.return_value = fake_now

        send_habit_reminders()
        mock_send.assert_called_once()
