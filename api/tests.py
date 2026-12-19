import pytest
from django.contrib.auth.models import User
from django.db import OperationalError
from rest_framework.test import APIClient

from .models import Progress, Task, UserTask

pytestmark = pytest.mark.django_db


@pytest.fixture
def student():
    return User.objects.create_user("learner")


@pytest.fixture
def client_as_student(student):
    client = APIClient()
    client.force_authenticate(student)
    return client


@pytest.fixture
def task():
    return Task.objects.create(title="Audit your water use", points=25, avatar_requirement="water")


def test_legacy_user_endpoints_only_return_own_account(client_as_student, student):
    other = User.objects.create_user("classmate")
    assert APIClient().get("/api/users/me/").status_code == 401
    assert client_as_student.get("/api/users/me/").json()["id"] == student.pk
    assert client_as_student.get(f"/api/users/{other.pk}/").status_code == 404


def test_registration_validates_password_and_ignores_privileged_fields():
    client = APIClient()
    data = {"username": "new-learner", "password": "12345678", "is_staff": True}
    assert client.post("/api/users/register/", data).status_code == 400
    data["password"] = "inventive frog sightings beyond midnight"
    assert client.post("/api/users/register/", data).status_code == 201
    user = User.objects.get(username=data["username"])
    assert user.check_password(data["password"])
    assert not user.is_staff


def test_progress_is_private_and_read_only(client_as_student, student):
    progress = Progress.objects.create(user=student, avatar_type="water", progress_percentage=20)
    other = User.objects.create_user("classmate")
    private = Progress.objects.create(user=other, avatar_type="water", progress_percentage=30)
    assert client_as_student.get(f"/api/progress/{private.pk}/").status_code == 404
    assert client_as_student.patch(f"/api/progress/{progress.pk}/", {"progress_percentage": 100}).status_code == 405
    assert client_as_student.post("/api/progress/update_progress/", {}).status_code == 405
    progress.refresh_from_db()
    assert progress.progress_percentage == 20


def test_submission_stays_pending_on_retry(client_as_student, student, task):
    endpoint = "/api/user-tasks/complete_task/"
    assert client_as_student.patch(f"/api/tasks/{task.pk}/", {"points": 1000}).status_code == 403
    assert client_as_student.post(endpoint, {"task_id": "invalid"}).status_code == 400
    assert client_as_student.post(endpoint, {"task_id": task.pk, "completed": True}).status_code == 201
    response = client_as_student.post(endpoint, {"task_id": task.pk})
    assert response.status_code == 200
    assert response.json()["completed"] is False
    assert UserTask.objects.filter(user=student, task=task).count() == 1
    student.userprofile.refresh_from_db()
    assert student.userprofile.total_points == 0
    assert not Progress.objects.filter(user=student).exists()


def test_leaderboard_requires_authentication(client_as_student, student):
    assert APIClient().get("/api/leaderboard/").status_code == 401
    result = client_as_student.get("/api/leaderboard/").json()
    assert result == [{"rank": 1, "username": student.username, "avatar": "earth", "total_points": 0, "level": 1}]


@pytest.mark.django_db
def test_database_readiness(client, monkeypatch):
    assert client.get("/health/live/").json() == {"status": "ok"}
    assert client.get("/health/ready/").json() == {"status": "ok"}

    def connection_unavailable():
        raise OperationalError("database unavailable")

    monkeypatch.setattr("prakruthi_backend.health.connection.cursor", connection_unavailable)
    response = client.get("/health/ready/")
    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}
    assert client.get("/health/live/").status_code == 200
