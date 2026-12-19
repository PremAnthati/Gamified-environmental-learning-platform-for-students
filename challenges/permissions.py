from django.db.models import Q

from accounts.permissions import role_for
from classrooms.permissions import classrooms_for

from .models import Challenge, Submission


def challenges_for(user):
    role = role_for(user)
    if role == "administrator":
        return Challenge.objects.all()
    rooms = classrooms_for(user)
    if role == "teacher":
        return Challenge.objects.filter(
            Q(classroom__in=rooms) | Q(classroom__isnull=True, published=True)
        )
    return Challenge.objects.filter(published=True).filter(
        Q(classroom__in=rooms) | Q(classroom__isnull=True)
    )


def reviewable_by(user):
    role = role_for(user)
    if role == "administrator":
        return Submission.objects.all()
    if role == "teacher":
        return Submission.objects.filter(challenge__classroom__teacher=user)
    return Submission.objects.none()


def submissions_for(user):
    if role_for(user) == "student":
        return Submission.objects.filter(student=user)
    return reviewable_by(user)
