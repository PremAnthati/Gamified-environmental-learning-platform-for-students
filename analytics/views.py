from django.contrib.auth import get_user_model
from django.db.models import Count, OuterRef, Q, Subquery, Sum, Value
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from accounts.permissions import TEACHER_GROUP, IsEducator, IsPlatformAdmin, IsStudent
from challenges.models import Submission
from classrooms.models import Membership
from classrooms.permissions import classrooms_for
from gamification.models import PointsTransaction

from .serializers import (
    OverviewSerializer,
    StudentDashboardSerializer,
    StudentSummarySerializer,
)
from .services import overview, student_dashboard

User = get_user_model()


class StudentDashboard(GenericAPIView):
    serializer_class = StudentDashboardSerializer
    permission_classes = [IsStudent]

    def get(self, request):
        return Response(
            self.get_serializer(
                student_dashboard(request.user, User.objects.filter(pk=request.user.pk))
            ).data
        )


class PlatformDashboard(GenericAPIView):
    serializer_class = OverviewSerializer
    permission_classes = [IsPlatformAdmin]

    def get(self, request):
        students = User.objects.filter(is_active=True, is_superuser=False).exclude(
            groups__name=TEACHER_GROUP
        )
        return Response(self.get_serializer(overview(students)).data)


class ClassroomDashboard(GenericAPIView):
    serializer_class = OverviewSerializer
    permission_classes = [IsEducator]

    @extend_schema(responses=OverviewSerializer)
    def get(self, request, classroom_id):
        room = get_object_or_404(classrooms_for(request.user), pk=classroom_id)
        return Response(
            self.get_serializer(
                overview(room.students.filter(is_active=True), classroom=room)
            ).data
        )


class ClassroomStudents(GenericAPIView):
    queryset = User.objects.none()
    serializer_class = StudentSummarySerializer
    permission_classes = [IsEducator]

    @extend_schema(responses=StudentSummarySerializer(many=True))
    def get(self, request, classroom_id):
        room = get_object_or_404(classrooms_for(request.user), pk=classroom_id)
        points = (
            PointsTransaction.objects.filter(student=OuterRef("pk"))
            .filter(
                Q(quiz__module__classrooms=room)
                | Q(submission__challenge__classroom=room)
            )
            .values("student")
            .annotate(total=Sum("points"))
            .values("total")
        )
        students = (
            room.students.filter(is_active=True)
            .annotate(
                membership_id=Subquery(
                    Membership.objects.filter(
                        classroom=room, student=OuterRef("pk")
                    ).values("id")
                ),
                lessons_completed=Count(
                    "lesson_completions",
                    filter=Q(lesson_completions__lesson__module__classrooms=room),
                    distinct=True,
                ),
                quizzes_passed=Count(
                    "quiz_attempts__quiz",
                    filter=Q(
                        quiz_attempts__passed=True,
                        quiz_attempts__quiz__module__classrooms=room,
                    ),
                    distinct=True,
                ),
                verified_activities=Count(
                    "challenge_submissions",
                    filter=Q(
                        challenge_submissions__challenge__classroom=room,
                        challenge_submissions__status=Submission.Status.APPROVED,
                    ),
                    distinct=True,
                ),
                points=Coalesce(Subquery(points), Value(0)),
            )
            .order_by("username", "id")
        )
        page = self.paginate_queryset(students)
        return self.get_paginated_response(self.get_serializer(page, many=True).data)
