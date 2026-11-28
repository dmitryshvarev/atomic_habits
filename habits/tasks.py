from celery import shared_task
from django.utils import timezone

from .models import Habit
from .services import send_telegram_message


@shared_task
def send_habit_reminders():
    """Проверяет привычки на текущую минуту и отправляет напоминания в Telegram."""
    now = timezone.localtime(timezone.now())
    today = now.date()

    habits = (
        Habit.objects.filter(
            time__hour=now.hour,
            time__minute=now.minute,
            is_pleasant=False,
            user__tg_chat_id__isnull=False,
        )
        .exclude(user__tg_chat_id="")
        .select_related("user", "related_habit")
    )

    for habit in habits:
        if habit.last_reminder:
            days_passed = (today - habit.last_reminder).days
            if days_passed < habit.periodicity:
                continue

        reward_text = habit.related_habit.action if habit.related_habit else (habit.reward or "отличное настроение")
        message = (
            f"⏰ Напоминание о привычке!\n"
            f"Я буду {habit.action} в {habit.time.strftime('%H:%M')} в {habit.place}.\n"
            f"🎁 Вознаграждение: {reward_text}."
        )

        if send_telegram_message(habit.user.tg_chat_id, message):
            habit.last_reminder = today
            habit.save(update_fields=["last_reminder"])
