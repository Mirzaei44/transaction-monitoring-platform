from rest_framework import serializers

from .models import Account, User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email"]


class AccountSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Account
        fields = [
            "id",
            "name",
            "user",
            "balance",
            "currency",
            "is_active",
            "created_at",
        ]