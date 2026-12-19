from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from accounts.permissions import IsStudent
from learning.services import modules_for

from .models import Attempt, Quiz
from .serializers import AttemptInput, AttemptSerializer, QuizSerializer
from .services import grade_quiz


class QuizViewSet(mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = Quiz.objects.none()
    serializer_class = QuizSerializer

    def get_queryset(self):
        queryset = Quiz.objects.filter(
            published=True, module__in=modules_for(self.request.user)
        )
        return (
            queryset.prefetch_related("questions__choices")
            if self.action == "retrieve"
            else queryset
        )

    @extend_schema(
        request=AttemptInput, responses={200: AttemptSerializer, 201: AttemptSerializer}
    )
    @action(detail=True, methods=["post"], permission_classes=[IsStudent])
    def attempts(self, request, pk=None):
        serializer = AttemptInput(data=request.data)
        serializer.is_valid(raise_exception=True)
        attempt, created = grade_quiz(
            self.get_object(), request.user, **serializer.validated_data
        )
        return Response(AttemptSerializer(attempt).data, status=201 if created else 200)


class AttemptViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Attempt.objects.none()
    serializer_class = AttemptSerializer
    permission_classes = [IsStudent]
    filterset_fields = ("quiz", "passed")

    def get_queryset(self):
        return (
            Attempt.objects.filter(student=self.request.user)
            .prefetch_related("answers")
            .order_by("-submitted_at", "-id")
        )
