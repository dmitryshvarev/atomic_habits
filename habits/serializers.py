from rest_framework import serializers

from .models import Habit
from .validators import HabitValidator


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = (
            "id",
            "user",
            "place",
            "time",
            "action",
            "is_pleasant",
            "related_habit",
            "periodicity",
            "reward",
            "duration",
            "is_public",
        )
        read_only_fields = ("user",)

    def validate(self, attrs):
        data = {}
        if self.instance:
            data = {
                "related_habit": self.instance.related_habit,
                "reward": self.instance.reward,
                "duration": self.instance.duration,
                "is_pleasant": self.instance.is_pleasant,
                "periodicity": self.instance.periodicity,
            }
        data.update(attrs)

        validator = HabitValidator()
        validator(data)
        return attrs
