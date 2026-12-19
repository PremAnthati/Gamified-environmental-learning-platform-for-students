from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("users", views.UserViewSet, basename="user")
router.register("progress", views.ProgressViewSet, basename="progress")
router.register("tasks", views.TaskViewSet)
router.register("user-tasks", views.UserTaskViewSet, basename="usertask")
router.register("leaderboard", views.LeaderboardViewSet, basename="leaderboard")

urlpatterns = router.urls
