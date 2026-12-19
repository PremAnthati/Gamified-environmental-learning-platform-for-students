from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, serializers, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.permissions import IsEducator, IsStudent

from .models import Challenge, Evidence, Submission
from .permissions import challenges_for, submissions_for
from .serializers import (
    ChallengeSerializer,
    DecisionInput,
    SubmissionInput,
    SubmissionSerializer,
)
from .services import review_submission, sanitize_image, submit_evidence


class ChallengeViewSet(
    mixins.CreateModelMixin, mixins.UpdateModelMixin, viewsets.ReadOnlyModelViewSet
):
    queryset = Challenge.objects.none()
    serializer_class = ChallengeSerializer
    filterset_fields = ("cadence", "classroom")
    search_fields = ("title", "instructions")

    def get_queryset(self):
        return (
            challenges_for(self.request.user)
            .select_related("classroom")
            .order_by("-starts_on", "-id")
        )

    def get_permissions(self):
        if self.action in {"create", "update", "partial_update"}:
            return [IsEducator()]
        if self.action == "submit":
            return [IsStudent()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        self.get_object()
        challenge = Challenge.objects.select_for_update().get(pk=kwargs["pk"])
        if not request.user.is_superuser and (
            not challenge.classroom_id
            or challenge.classroom.teacher_id != request.user.pk
        ):
            raise serializers.ValidationError(
                "You can manage challenges in your own classrooms."
            )
        serializer = self.get_serializer(
            challenge, data=request.data, partial=kwargs.get("partial", False)
        )
        serializer.is_valid(raise_exception=True)
        if challenge.submissions.exists() and any(
            field in serializer.validated_data
            and serializer.validated_data[field] != getattr(challenge, field)
            for field in ("starts_on", "classroom", "cadence")
        ):
            raise serializers.ValidationError(
                "Start date, classroom and cadence cannot change after a submission."
            )
        serializer.save()
        return Response(serializer.data)

    @extend_schema(
        request=SubmissionInput,
        responses={200: SubmissionSerializer, 201: SubmissionSerializer},
    )
    @action(detail=True, methods=["post"], parser_classes=[MultiPartParser])
    def submit(self, request, pk=None):
        self.get_object()
        serializer = SubmissionInput(data=request.data)
        serializer.is_valid(raise_exception=True)
        image = sanitize_image(serializer.validated_data["evidence"])
        submission, created = submit_evidence(
            request.user, pk, serializer.validated_data["notes"], image
        )
        return Response(
            SubmissionSerializer(submission).data, status=201 if created else 200
        )


class SubmissionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Submission.objects.none()
    serializer_class = SubmissionSerializer
    filterset_fields = ("status", "challenge", "challenge__classroom")

    def get_queryset(self):
        return (
            submissions_for(self.request.user)
            .select_related(
                "student",
                "challenge",
                "review__reviewer",
            )
            .order_by("-submitted_at", "-id")
        )

    @extend_schema(request=DecisionInput, responses=SubmissionSerializer)
    @action(detail=True, methods=["post"], permission_classes=[IsEducator])
    def review(self, request, pk=None):
        serializer = DecisionInput(data=request.data)
        serializer.is_valid(raise_exception=True)
        submission = review_submission(request.user, pk, **serializer.validated_data)
        return Response(SubmissionSerializer(submission).data)

    @extend_schema(responses={(200, "image/jpeg"): OpenApiTypes.BINARY})
    @action(detail=True, methods=["get"])
    def evidence(self, request, pk=None):
        evidence = get_object_or_404(Evidence, submission=self.get_object())
        return HttpResponse(
            bytes(evidence.image),
            content_type="image/jpeg",
            headers={
                "Cache-Control": "private, no-store",
                "Content-Disposition": 'inline; filename="evidence.jpg"',
            },
        )
