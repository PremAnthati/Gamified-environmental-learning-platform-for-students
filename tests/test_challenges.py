from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connection, connections, transaction
from django.utils import timezone

from challenges.models import Evidence, Review, Submission
from challenges.services import review_submission
from gamification.models import PointsTransaction
from notifications.models import Notification

from .conftest import client_for


def test_upload_review_notifications_and_scope(school, challenge, evidence_file):
    student = school["client"]
    teacher = school["educator"]
    other_teacher = client_for(school["outsider"])
    submit_url = f"/api/v1/challenges/{challenge.pk}/submit/"
    assert (
        client_for(school["other"])
        .get(f"/api/v1/challenges/{challenge.pk}/")
        .status_code
        == 404
    )
    invalid = SimpleUploadedFile("notes.png", b"plain text", content_type="image/png")
    assert (
        student.post(submit_url, {"evidence": invalid}, format="multipart").status_code
        == 400
    )
    large = SimpleUploadedFile(
        "large.png", b"x" * (4 * 1024 * 1024), content_type="image/png"
    )
    assert (
        student.post(submit_url, {"evidence": large}, format="multipart").status_code
        == 413
    )
    response = student.post(
        submit_url,
        {"evidence": evidence_file, "notes": "A tally", "reward": 500},
        format="multipart",
    )
    assert response.status_code == 201, response.json()
    row = response.json()
    assert row["reward"] == 40 and row["status"] == "pending"
    assert PointsTransaction.objects.count() == 0
    root = f"/api/v1/submissions/{row['id']}"
    assert other_teacher.get(f"{root}/evidence/").status_code == 404
    evidence = teacher.get(f"{root}/evidence/")
    assert evidence.status_code == 200 and evidence["Content-Type"] == "image/jpeg"
    assert "no-store" in evidence["Cache-Control"]
    assert bytes(Evidence.objects.get().image).startswith(b"\xff\xd8")
    assert (
        student.post(
            f"{root}/review/", {"decision": "approved"}, format="json"
        ).status_code
        == 403
    )
    assert (
        other_teacher.post(
            f"{root}/review/", {"decision": "approved"}, format="json"
        ).status_code
        == 404
    )
    assert (
        teacher.post(
            f"{root}/review/", {"decision": "approved"}, format="json"
        ).status_code
        == 200
    )
    assert (
        teacher.post(
            f"{root}/review/", {"decision": "approved"}, format="json"
        ).status_code
        == 200
    )
    assert (
        teacher.post(
            f"{root}/review/", {"decision": "rejected"}, format="json"
        ).status_code
        == 400
    )
    assert PointsTransaction.objects.get().points == 40
    assert Review.objects.count() == 1
    notification = student.get("/api/v1/notifications/").json()["results"][0]
    assert (
        student.post(f"/api/v1/notifications/{notification['id']}/read/").status_code
        == 204
    )
    assert student.get(f"/api/v1/notifications/{notification['id']}/").json()["read_at"]
    assert (
        teacher.get(f"/api/v1/notifications/{notification['id']}/").status_code == 404
    )
    overview = teacher.get(f"/api/v1/analytics/classrooms/{school['room'].pk}/").json()
    assert overview["activities"]["verified"] == 1


@pytest.mark.django_db(transaction=True)
def test_concurrent_approval_awards_once(transactional_db):
    from django.contrib.auth.models import User

    from challenges.models import Challenge

    assert connection.vendor == "postgresql"
    student = User.objects.create_user("concurrent-student")
    teacher = User.objects.create_superuser("concurrent-reviewer")
    today = timezone.localdate()
    challenge = Challenge.objects.create(
        creator=teacher,
        title="Review challenge",
        reward=30,
        starts_on=today,
        ends_on=today,
    )
    submission = Submission.objects.create(
        student=student, challenge=challenge, period_start=today, reward=30
    )
    barrier = Barrier(2)

    def approve():
        try:
            with transaction.atomic():
                reviewer = User.objects.get(pk=teacher.pk)
                barrier.wait(timeout=5)
                return review_submission(reviewer, submission.pk, "approved", "").status
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = [executor.submit(approve), executor.submit(approve)]
        assert [item.result(timeout=10) for item in results] == ["approved", "approved"]
    assert PointsTransaction.objects.get().points == 30
    assert Review.objects.count() == 1
    assert Notification.objects.count() == 1


def test_rejection_preserves_snapshot_and_does_not_award(
    school, challenge, evidence_file
):
    url = f"/api/v1/challenges/{challenge.pk}/submit/"
    submission = school["client"].post(
        url, {"evidence": evidence_file}, format="multipart"
    )
    assert submission.status_code == 201
    challenge_url = f"/api/v1/challenges/{challenge.pk}/"
    res = school["educator"].patch(challenge_url, {"reward": 90}, format="json")
    assert res.status_code == 200
    assert (
        school["educator"]
        .patch(challenge_url, {"cadence": "weekly"}, format="json")
        .status_code
        == 400
    )
    root = f"/api/v1/submissions/{submission.json()['id']}/"
    reviewed = school["educator"].post(
        f"{root}review/", {"decision": "rejected", "remarks": "Evidence incomplete."}
    )
    assert reviewed.status_code == 200
    assert reviewed.json()["status"] == "rejected"
    assert reviewed.json()["reward"] == 40
    assert Notification.objects.get().review.remarks == "Evidence incomplete."
    assert not PointsTransaction.objects.exists()
