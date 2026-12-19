from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import mixins, serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.permissions import IsEducator, role_for

from .models import Classroom
from .permissions import classrooms_for
from .serializers import ClassroomSerializer, MembershipSerializer


class ClassroomViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Classroom.objects.none()
    serializer_class = ClassroomSerializer
    search_fields = ("name",)
    filterset_fields = ("archived",)

    def get_queryset(self):
        return (
            classrooms_for(self.request.user).select_related("teacher").order_by("id")
        )

    def get_permissions(self):
        permission = (
            IsAuthenticated if self.action in {"list", "retrieve"} else IsEducator
        )
        return [permission()]

    def perform_create(self, serializer):
        serializer.save(teacher=self.request.user)

    @extend_schema(responses=MembershipSerializer(many=True))
    @action(detail=True, methods=["get"])
    def members(self, request, pk=None):
        rows = self.get_object().membership_set.select_related("student").order_by("id")
        page = self.paginate_queryset(rows)
        return self.get_paginated_response(MembershipSerializer(page, many=True).data)

    @extend_schema(request=MembershipSerializer, responses={201: MembershipSerializer})
    @members.mapping.post
    def add_member(self, request, pk=None):
        classroom = self.get_object()
        serializer = MembershipSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        student = (
            get_user_model()
            .objects.filter(
                username=serializer.validated_data["student"]["username"],
                is_active=True,
            )
            .first()
        )
        if classroom.archived or student is None or role_for(student) != "student":
            raise serializers.ValidationError("Select an active student and classroom.")
        membership, _ = classroom.membership_set.get_or_create(student=student)
        return Response(MembershipSerializer(membership).data, status=201)

    @extend_schema(
        parameters=[OpenApiParameter("member_id", int, OpenApiParameter.PATH)],
        request=None,
        responses={204: None},
    )
    @action(detail=True, methods=["delete"], url_path=r"members/(?P<member_id>[0-9]+)")
    def remove_member(self, request, pk=None, member_id=None):
        classroom = self.get_object()
        get_object_or_404(classroom.membership_set, pk=member_id).delete()
        return Response(status=204)
