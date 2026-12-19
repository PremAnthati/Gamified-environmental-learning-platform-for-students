from django.urls import include, path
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


router = DefaultRouter()
router.register("classrooms", ClassroomViewSet, basename="classroom")

router.register("modules", ModuleViewSet, basename="module")
router.register("lessons", LessonViewSet, basename="lesson")
router.register("quizzes", QuizViewSet, basename="quiz")
router.register("attempts", AttemptViewSet, basename="attempt")
router.register("challenges", ChallengeViewSet, basename="challenge")
router.register("submissions", SubmissionViewSet, basename="submission")
router.register("notifications", NotificationViewSet, basename="notification")
router.register("points", PointsViewSet, basename="points")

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
]
