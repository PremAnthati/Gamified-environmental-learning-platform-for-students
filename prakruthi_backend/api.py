from django.http import JsonResponse
from django.urls import include, path, re_path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
from rest_framework.views import exception_handler

from analytics.views import (
    ClassroomDashboard,
    ClassroomStudents,
    PlatformDashboard,
    StudentDashboard,
)
from challenges.views import ChallengeViewSet, SubmissionViewSet
from classrooms.views import ClassroomViewSet
from gamification.views import BadgeView, LeaderboardView, PointsViewSet
from learning.views import LessonViewSet, ModuleViewSet
from notifications.views import NotificationViewSet
from quizzes.views import AttemptViewSet, QuizViewSet


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None and context["request"].path.startswith("/api/v1/"):
        response.data = {
            "error": {"status": response.status_code, "details": response.data}
        }
    return response


def api_not_found(request):
    return JsonResponse(
        {"error": {"status": 404, "details": {"detail": "Not found."}}}, status=404
    )


router = DefaultRouter()
for prefix, viewset, name in (
    ("classrooms", ClassroomViewSet, "classroom"),
    ("modules", ModuleViewSet, "module"),
    ("lessons", LessonViewSet, "lesson"),
    ("quizzes", QuizViewSet, "quiz"),
    ("attempts", AttemptViewSet, "attempt"),
    ("challenges", ChallengeViewSet, "challenge"),
    ("submissions", SubmissionViewSet, "submission"),
    ("notifications", NotificationViewSet, "notification"),
    ("points", PointsViewSet, "points"),
):
    viewset.lookup_value_regex = r"[0-9]{1,19}"
    router.register(prefix, viewset, basename=name)

urlpatterns = [
    path("analytics/student/", StudentDashboard.as_view(), name="student-dashboard"),
    path("analytics/platform/", PlatformDashboard.as_view(), name="platform-dashboard"),
    path(
        "analytics/classrooms/<int:classroom_id>/",
        ClassroomDashboard.as_view(),
        name="classroom-dashboard",
    ),
    path(
        "analytics/classrooms/<int:classroom_id>/students/",
        ClassroomStudents.as_view(),
        name="classroom-students",
    ),
    path("badges/", BadgeView.as_view(), name="badges"),
    path("leaderboard/", LeaderboardView.as_view(), name="leaderboard"),
    path("auth/", include("accounts.urls")),
    path(
        "schema/",
        SpectacularAPIView.as_view(urlconf="prakruthi_backend.schema_urls"),
        name="schema",
    ),
    path("docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger"),
    path("", include(router.urls)),
    re_path(r"^.+/$", api_not_found),
]
