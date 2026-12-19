from django.db.models import Exists, OuterRef, Prefetch
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from accounts.permissions import IsEducator, IsStudent
from classrooms.permissions import classrooms_for
from quizzes.models import Quiz

from .models import Lesson, LessonCompletion, Module, ModuleAssignment
from .serializers import (
    AssignmentSerializer,
    LessonSerializer,
    ModuleDetailSerializer,
    ModuleSerializer,
)
from .services import modules_for, with_progress


class ModuleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Module.objects.none()
    serializer_class = ModuleSerializer
    search_fields = ("title", "summary")
    filterset_fields = ("difficulty",)

    def get_queryset(self):
        user = self.request.user
        queryset = with_progress(modules_for(user), user).order_by("title", "id")
        if self.action == "retrieve":
            return queryset.prefetch_related(
                Prefetch(
                    "lessons",
                    queryset=Lesson.objects.annotate(
                        completed=Exists(
                            LessonCompletion.objects.filter(
                                lesson_id=OuterRef("pk"), student=user
                            )
                        ),
                    ),
                ),
                Prefetch(
                    "quizzes",
                    queryset=Quiz.objects.filter(published=True).order_by("id"),
                    to_attr="available_quizzes",
                ),
            )
        return queryset

    def get_serializer_class(self):
        return ModuleDetailSerializer if self.action == "retrieve" else ModuleSerializer

    @extend_schema(request=AssignmentSerializer, responses={204: None})
    @action(detail=True, methods=["post"], permission_classes=[IsEducator])
    def assign(self, request, pk=None):
        module = get_object_or_404(Module.objects.filter(published=True), pk=pk)
        serializer = AssignmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        room = get_object_or_404(
            classrooms_for(request.user),
            pk=serializer.validated_data["classroom"],
            archived=False,
        )
        ModuleAssignment.objects.get_or_create(module=module, classroom=room)
        return Response(status=204)


class LessonViewSet(viewsets.GenericViewSet):
    queryset = Lesson.objects.none()
    serializer_class = LessonSerializer

    @extend_schema(request=None, responses={204: None})
    @action(detail=True, methods=["post"], permission_classes=[IsStudent])
    def complete(self, request, pk=None):
        lesson = get_object_or_404(Lesson, pk=pk, module__in=modules_for(request.user))
        LessonCompletion.objects.get_or_create(student=request.user, lesson=lesson)
        return Response(status=204)
