from rest_framework.serializers import ValidationError


class HabitValidator:
    """Комплексный валидатор бизнес-логики привычек по книге «Атомные привычки»."""

    def __call__(self, attrs):
        related_habit = attrs.get("related_habit")
        reward = attrs.get("reward")
        duration = attrs.get("duration")
        is_pleasant = attrs.get("is_pleasant")
        periodicity = attrs.get("periodicity")

        # 1. Исключить одновременный выбор связанной привычки и вознаграждения
        if related_habit and reward:
            raise ValidationError(
                "Нельзя одновременно выбрать связанную привычку и указать вознаграждение."
            )

        # 2. Время выполнения должно быть не больше 120 секунд
        if duration is not None and duration > 120:
            raise ValidationError(
                "Время выполнения привычки не должно превышать 120 секунд."
            )

        # 3. В связанные привычки могут попадать только привычки с признаком приятной
        if related_habit and not related_habit.is_pleasant:
            raise ValidationError(
                "В связанные привычки могут попадать только приятные привычки."
            )

        # 4. У приятной привычки не может быть вознаграждения или связанной привычки
        if is_pleasant and (reward or related_habit):
            raise ValidationError(
                "У приятной привычки не может быть вознаграждения или связанной привычки."
            )

        # 5. Нельзя выполнять привычку реже, чем 1 раз в 7 дней
        if periodicity is not None and (periodicity < 1 or periodicity > 7):
            raise ValidationError(
                "Периодичность выполнения привычки должна быть от 1 до 7 дней."
            )
