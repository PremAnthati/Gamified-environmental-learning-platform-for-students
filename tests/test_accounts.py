from urllib.parse import parse_qs, urlsplit

import pytest
from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from rest_framework.test import APIClient

from accounts.models import Account

from .conftest import PASSWORD, client_for

pytestmark = pytest.mark.django_db


def email_payload():
    payload = parse_qs(urlsplit(mail.outbox[-1].body).query)
    return {"user": int(payload["user"][0]), "token": payload["token"][0]}


def test_cookie_login_registration_verification_reset_and_logout(
    django_capture_on_commit_callbacks,
):
    cache.clear()
    client = APIClient(enforce_csrf_checks=True)
    registration = {
        "username": "new-student",
        "email": "student@example.test",
        "password": PASSWORD,
        "role": "teacher",
    }
    assert (
        client.post("/api/v1/auth/register/", registration, format="json").status_code
        == 403
    )

    def post(path, data=None):
        return client.post(
            f"/api/v1/auth/{path}/",
            data=data,
            format="json",
            HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value,
        )

    assert client.get("/api/v1/auth/csrf/").status_code == 200
    with django_capture_on_commit_callbacks(execute=True):
        assert post("register", registration).status_code == 201
    assert not User.objects.get(username="new-student").is_active
    assert (
        post("login", {"username": "new-student", "password": PASSWORD}).status_code
        == 401
    )
    verification = email_payload()
    assert post("verify", verification).status_code == 200
    assert post("verify", verification).status_code == 400
    login = post("login", {"username": "new-student", "password": PASSWORD})
    assert login.status_code == 200
    assert login.json()["role"] == "student"
    assert "sessionid" in client.cookies
    assert "token" not in login.json()
    assert client.get("/api/v1/auth/me/").status_code == 200
    assert (
        client.patch(
            "/api/v1/auth/me/", {"first_name": "New"}, format="json"
        ).status_code
        == 403
    )
    assert post("logout").status_code == 204
    assert client.get("/api/v1/auth/me/").status_code == 403
    assert post("reset/request", {"email": "STUDENT@example.test"}).status_code == 202
    reset = email_payload()
    new_password = "A canoe floats beside the cedar trees."
    assert post("reset", {**reset, "password": new_password}).status_code == 200
    assert post("reset", {**reset, "password": new_password}).status_code == 400
    assert (
        post("login", {"username": "new-student", "password": new_password}).status_code
        == 200
    )


def test_registration_validation_and_legacy_token_isolation():
    from rest_framework.authtoken.models import Token

    client = APIClient()
    user = User.objects.create_user("existing")
    Account.objects.create(user=user, email="already@example.test")
    assert (
        client.post(
            "/api/v1/auth/register/",
            {
                "username": "new",
                "email": "ALREADY@example.test",
                "password": PASSWORD,
            },
            format="json",
        ).status_code
        == 400
    )
    assert not User.objects.filter(username="new").exists()
    token = Token.objects.create(user=user)
    client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
    assert client.get("/api/v1/auth/me/").status_code == 403


def test_role_and_classroom_boundaries(school):
    student = school["client"]
    teacher = school["educator"]
    outsider = client_for(school["outsider"])
    room = school["room"]
    assert student.post("/api/v1/classrooms/", {"name": "My room"}).status_code == 403
    assert (
        teacher.post("/api/v1/classrooms/", {"name": "Another classroom"}).status_code
        == 201
    )
    assert outsider.get(f"/api/v1/classrooms/{room.pk}/").status_code == 404
    assert outsider.get(f"/api/v1/analytics/classrooms/{room.pk}/").status_code == 404
    assert student.get(f"/api/v1/classrooms/{room.pk}/members/").status_code == 403
    assert (
        teacher.post(
            f"/api/v1/classrooms/{room.pk}/members/",
            {"username": "outsider"},
            format="json",
        ).status_code
        == 201
    )
    assert (
        client_for(school["other"]).get(f"/api/v1/classrooms/{room.pk}/").status_code
        == 200
    )
    assert (
        teacher.patch(
            f"/api/v1/classrooms/{room.pk}/", {"archived": True}, format="json"
        ).status_code
        == 200
    )
    assert student.get(f"/api/v1/classrooms/{room.pk}/").status_code == 404
    assert teacher.get("/api/v1/analytics/platform/").status_code == 403
    assert (
        client_for(school["admin"]).get("/api/v1/analytics/platform/").status_code
        == 200
    )


def test_removing_membership_revokes_access(school):
    room = school["room"]
    teacher = school["educator"]
    student = school["client"]
    endpoint = f"/api/v1/classrooms/{room.pk}"
    members = teacher.get(f"{endpoint}/members/").json()["results"]
    assert members[0]["username"] == "learner"
    assert teacher.delete(f"{endpoint}/members/{members[0]['id']}/").status_code == 204
    assert student.get(f"{endpoint}/").status_code == 404


def test_versioned_api_returns_standard_errors_for_malformed_identifiers(school):
    response = school["client"].get("/api/v1/classrooms/invalid/")
    assert response.status_code == 404
    assert response.json()["error"]["status"] == 404
