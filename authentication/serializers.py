from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from users.models import User


class RegisterInputSerializer(serializers.ModelSerializer):
    password = serializers.CharField(validators=[validate_password])
    confirm_password = serializers.CharField()

    class Meta:
        model = User
        fields = (
            "first_name",
            "last_name",
            "email",
            "username",
            "password",
            "confirm_password",
        )

    def validate(self, attrs: dict):
        if attrs.get("password") != attrs.get("confirm_password"):
            raise ValidationError({"confirm_password": "password and confirm_password not match"})

        attrs.pop("confirm_password")

        return super().validate(attrs)


class LoginInputSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()


class RefreshInputSerializer(serializers.Serializer):
    refresh_token = serializers.CharField()


class TokenOutputSerializer(serializers.Serializer):
    access_token = serializers.CharField()
    refresh_token = serializers.CharField()
