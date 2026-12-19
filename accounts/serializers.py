from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .permissions import role_for

User = get_user_model()


class PasswordField(serializers.CharField):
    def __init__(self, **kwargs):
        super().__init__(
            write_only=True, trim_whitespace=False, max_length=256, **kwargs
        )


class RegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(
        max_length=150, validators=[User.username_validator]
    )
    email = serializers.EmailField()
    password = PasswordField()

    def validate(self, attrs):
        attrs["email"] = attrs["email"].casefold()
        validate_password(
            attrs["password"], User(username=attrs["username"], email=attrs["email"])
        )
        return attrs


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = PasswordField()


class EmailSerializer(serializers.Serializer):
    email = serializers.EmailField()


class TokenSerializer(serializers.Serializer):
    user = serializers.IntegerField(min_value=1, max_value=2**63 - 1)
    token = serializers.CharField(max_length=128)


class ResetSerializer(TokenSerializer):
    password = PasswordField()

    def validate_password(self, value):
        user_id = self.initial_data.get("user")
        user = (
            User.objects.filter(pk=user_id).first()
            if str(user_id).isascii()
            and str(user_id).isdigit()
            and len(str(user_id)) < 19
            else None
        )
        validate_password(value, user)
        return value


class ProfileSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()
    show_on_leaderboard = serializers.BooleanField(
        source="account.show_on_leaderboard", default=False
    )

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "show_on_leaderboard",
        )
        read_only_fields = ("id", "username", "email", "role")

    def get_role(self, obj) -> str:
        return role_for(obj)

    def update(self, instance, validated_data):
        account_data = validated_data.pop("account", None)
        if account_data:
            if not hasattr(instance, "account") or not instance.account.verified_at:
                raise serializers.ValidationError(
                    {"show_on_leaderboard": "A verified account is required."}
                )
            instance.account.show_on_leaderboard = account_data["show_on_leaderboard"]
            instance.account.save(update_fields=["show_on_leaderboard"])
        return super().update(instance, validated_data)
