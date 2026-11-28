from rest_framework import serializers
from .models import User


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ("id", "email", "password", "tg_chat_id")

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class TelegramBindSerializer(serializers.Serializer):
    tg_chat_id = serializers.CharField(
        max_length=50, help_text="Chat ID пользователя в Telegram"
    )
