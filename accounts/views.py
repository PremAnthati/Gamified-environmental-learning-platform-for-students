from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError, transaction
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from drf_spectacular.utils import extend_schema
from rest_framework import generics, serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from . import services
from .models import Account
from .serializers import (
    EmailSerializer,
    LoginSerializer,
    ProfileSerializer,
    RegistrationSerializer,
    ResetSerializer,
    TokenSerializer,
)


class MessageSerializer(serializers.Serializer):
    detail = serializers.CharField()


class CsrfSerializer(serializers.Serializer):
    csrfToken = serializers.CharField()


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(responses=CsrfSerializer)
    def get(self, request):
        return Response({"csrfToken": get_token(request._request)})


@method_decorator(csrf_protect, name="dispatch")
class PublicAccountView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "account"


class RegisterView(PublicAccountView):
    @extend_schema(request=RegistrationSerializer, responses={201: MessageSerializer})
    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            services.register(**serializer.validated_data)
        except IntegrityError:
            raise serializers.ValidationError(
                "This username or email is unavailable."
            ) from None
        return Response(
            {"detail": "Check your email to verify your account."},
            status=status.HTTP_201_CREATED,
        )


class LoginView(PublicAccountView):
    @extend_schema(request=LoginSerializer, responses=ProfileSerializer)
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(request=request._request, **serializer.validated_data)
        if user is None:
            return Response(
                {"detail": "Invalid credentials."}, status=status.HTTP_401_UNAUTHORIZED
            )
        login(request._request, user)
        return Response(ProfileSerializer(user).data)


class LogoutView(APIView):
    @extend_schema(request=None, responses={204: None})
    def post(self, request):
        logout(request._request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class VerifyView(PublicAccountView):
    @extend_schema(request=TokenSerializer, responses=MessageSerializer)
    def post(self, request):
        serializer = TokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not services.verify_email(
            serializer.validated_data["user"], serializer.validated_data["token"]
        ):
            raise serializers.ValidationError(
                "The verification link is invalid or expired."
            )
        return Response({"detail": "Email verified. You can sign in."})


class AccountEmailView(PublicAccountView):
    purpose = None

    @extend_schema(request=EmailSerializer, responses={202: MessageSerializer})
    def post(self, request):
        serializer = EmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        accounts = Account.objects.select_related("user").filter(
            email=serializer.validated_data["email"].casefold()
        )
        if self.purpose == "verify":
            accounts = accounts.filter(verified_at__isnull=True)
        else:
            accounts = accounts.filter(verified_at__isnull=False, user__is_active=True)
        account = accounts.first()
        if account:
            services.send_account_link(account.user, self.purpose)
        return Response(
            {"detail": "If the account is eligible, an email will arrive shortly."},
            status=202,
        )


class ResetView(PublicAccountView):
    @extend_schema(request=ResetSerializer, responses=MessageSerializer)
    def post(self, request):
        serializer = ResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if not services.reset_password(data["user"], data["token"], data["password"]):
            raise serializers.ValidationError("The reset link is invalid or expired.")
        return Response({"detail": "Password updated."})


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    http_method_names = ["get", "patch", "head", "options"]

    def get_object(self):
        return self.request.user

    def perform_update(self, serializer):
        with transaction.atomic():
            serializer.save()
