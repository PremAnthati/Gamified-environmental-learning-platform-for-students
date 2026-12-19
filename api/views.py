from django.contrib.auth import authenticate, get_user_model
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from .models import Progress, Task, UserTask
from .serializers import (
    AvatarSerializer,
    LoginSerializer,
    ProgressSerializer,
    TaskSerializer,
    TaskSubmissionSerializer,
    UserSerializer,
    UserTaskSerializer,
)

User = get_user_model()


class LegacyView:
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    pagination_class = None
    filter_backends = []


class UserViewSet(LegacyView, viewsets.ViewSet):
    @action(detail=False, methods=["post"], permission_classes=[AllowAny])
    def register(self, request):
        serializer = UserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {"user": UserSerializer(user).data, "token": token.key},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=["post"], permission_classes=[AllowAny])
    def login(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(request=request, **serializer.validated_data)
        if user is None:
            return Response(
                {"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED
            )
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"user": UserSerializer(user).data, "token": token.key})

    @action(detail=False, methods=["get"])
    def me(self, request):
        return Response(UserSerializer(request.user).data)

    @action(detail=False, methods=["post"])
    def update_profile(self, request):
        serializer = AvatarSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile = request.user.userprofile
        profile.avatar = serializer.validated_data["avatar"]
        profile.save(update_fields=["avatar"])
        return Response({"message": "Profile updated"})


class ProgressViewSet(LegacyView, viewsets.ReadOnlyModelViewSet):
    serializer_class = ProgressSerializer

    def get_queryset(self):
        return Progress.objects.filter(user=self.request.user).order_by("pk")


class TaskViewSet(LegacyView, viewsets.ModelViewSet):
    queryset = Task.objects.filter(is_active=True).order_by("pk")
    serializer_class = TaskSerializer

    def get_permissions(self):
        permission = AllowAny if self.action in {"list", "retrieve"} else IsAdminUser
        return [permission()]


class UserTaskViewSet(LegacyView, viewsets.ReadOnlyModelViewSet):
    serializer_class = UserTaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            UserTask.objects.filter(user=self.request.user)
            .select_related("task")
            .order_by("pk")
        )

    @action(detail=False, methods=["post"])
    def complete_task(self, request):
        serializer = TaskSubmissionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        task = get_object_or_404(
            Task, pk=serializer.validated_data["task_id"], is_active=True
        )
        submission, created = UserTask.objects.get_or_create(
            user=request.user,
            task=task,
            defaults={"proof_url": serializer.validated_data.get("proof_url")},
        )
        return Response(
            UserTaskSerializer(submission).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class LeaderboardViewSet(LegacyView, viewsets.ViewSet):
    def list(self, request):
        users = (
            User.objects.filter(is_active=True, userprofile__isnull=False)
            .order_by("-userprofile__total_points", "pk")
            .values(
                "username",
                "userprofile__avatar",
                "userprofile__total_points",
                "userprofile__level",
            )[:10]
        )
        return Response(
            [
                {
                    "rank": rank,
                    "username": row["username"],
                    "avatar": row["userprofile__avatar"],
                    "total_points": row["userprofile__total_points"],
                    "level": row["userprofile__level"],
                }
                for rank, row in enumerate(users, start=1)
            ]
        )
