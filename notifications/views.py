from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Notification
from .serializers import NotificationSerializer


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Notification.objects.none()
    serializer_class = NotificationSerializer
    filterset_fields = ("read_at",)

    def get_queryset(self):
        return (
            Notification.objects.filter(recipient=self.request.user)
            .select_related(
                "review__submission__challenge",
            )
            .order_by("-created_at", "-id")
        )

    @extend_schema(request=None, responses={204: None})
    @action(detail=True, methods=["post"])
    def read(self, request, pk=None):
        notification = self.get_object()
        self.get_queryset().filter(pk=notification.pk, read_at__isnull=True).update(
            read_at=timezone.now()
        )
        return Response(status=204)
