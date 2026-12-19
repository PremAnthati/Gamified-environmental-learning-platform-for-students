from uuid import uuid4

import pytest
from django.core.management import call_command
from django.db import IntegrityError, transaction

from gamification.models import Achievement, Badge, PointsTransaction
from learning.models import LessonCompletion, Module
from quizzes.models import Attempt, Choice

from .conftest import client_for


def test_assignment_scoped_learning_and_server_graded_rewards(school, learning_content):
    module, lesson, quiz, question, right, wrong = learning_content
    student = school["client"]
    other = client_for(school["other"])
    Badge.objects.create(code="first", name="First step", points_required=20)
    assert other.get(f"/api/v1/modules/{module.pk}/").status_code == 404
    assert other.post(f"/api/v1/lessons/{lesson.pk}/complete/").status_code == 404
    assert (
        student.get(f"/api/v1/modules/{module.pk}/").json()["progress"]["percent"] == 0
    )
    endpoint = f"/api/v1/lessons/{lesson.pk}/complete/"
    assert student.post(endpoint, {"percent": 100}).status_code == 204
    assert student.post(endpoint).status_code == 204
    assert LessonCompletion.objects.count() == 1
    assert (
        student.get(f"/api/v1/modules/{module.pk}/").json()["progress"]["percent"] == 50
    )
    question_data = student.get(f"/api/v1/quizzes/{quiz.pk}/").json()["questions"][0]
    assert "explanation" not in question_data
    assert "correct" not in question_data["choices"][0]
    attempt_url = f"/api/v1/quizzes/{quiz.pk}/attempts/"

    def payload(choice, key=None):
        return {
            "submission_key": key or str(uuid4()),
            "answers": [{"question": question.pk, "choice": choice}],
        }

    assert student.post(attempt_url, payload(999), format="json").status_code == 400
    assert (
        student.post(
            attempt_url, {"submission_key": str(uuid4()), "answers": []}, format="json"
        ).status_code
        == 400
    )
    failed = student.post(attempt_url, payload(wrong.pk), format="json")
    assert failed.status_code == 201
    assert not failed.json()["passed"]
    assert failed.json()["answers"][0]["explanation"]
    assert PointsTransaction.objects.count() == 0
    submission = payload(right.pk)
    assert student.post(attempt_url, submission, format="json").status_code == 201
    assert student.post(attempt_url, submission, format="json").status_code == 200
    assert (
        student.post(
            attempt_url, payload(wrong.pk, submission["submission_key"]), format="json"
        ).status_code
        == 400
    )
    assert (
        student.post(attempt_url, payload(right.pk), format="json").status_code == 201
    )
    assert Attempt.objects.count() == 3
    assert PointsTransaction.objects.get().points == 20
    assert Achievement.objects.count() == 1
    assert student.get(f"/api/v1/modules/{module.pk}/").json()["progress"]["complete"]
    dashboard = student.get("/api/v1/analytics/student/").json()
    assert dashboard["modules_completed"] == dashboard["modules_available"] == 1
    assert dashboard["points"] == 20
    assert dashboard["streak"] == 1
    assert student.get("/api/v1/badges/").json()[0]["earned_at"]
    assert student.get("/api/v1/points/").json()["count"] == 1
    assert other.get("/api/v1/attempts/").json()["count"] == 0
    assert student.get("/api/v1/leaderboard/").json()["count"] == 0
    assert (
        student.patch(
            "/api/v1/auth/me/", {"show_on_leaderboard": True}, format="json"
        ).status_code
        == 200
    )
    assert student.get("/api/v1/leaderboard/").json()["results"][0]["points"] == 20
    assert (
        other.get(f"/api/v1/leaderboard/?classroom={school['room'].pk}").status_code
        == 404
    )


def test_seed_curriculum_and_question_constraint(school, learning_content):
    call_command("seed_curriculum")
    call_command("seed_curriculum")
    assert Module.objects.filter(open_enrollment=True).count() == 6
    with pytest.raises(IntegrityError), transaction.atomic():
        Choice.objects.create(
            question=learning_content[3], text="Duplicate answer", correct=True
        )
