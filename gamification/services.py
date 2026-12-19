from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from .models import Achievement, Badge, PointsTransaction

LEVEL_POINTS = 100
QUIZ_POINTS = 20


@transaction.atomic
def award_points(student, points, *, submission=None, quiz=None):
    get_user_model().objects.select_for_update().only("id").get(pk=student.pk)
    entry, created = PointsTransaction.objects.get_or_create(
        student=student,
        submission=submission,
        quiz=quiz,
        defaults={"points": points},
    )
    if created:
        total = PointsTransaction.objects.filter(student=student).aggregate(
            total=Sum("points", default=0)
        )["total"]
        earned = Achievement.objects.filter(student=student).values("badge_id")
        badges = Badge.objects.filter(points_required__lte=total).exclude(pk__in=earned)
        Achievement.objects.bulk_create(
            [Achievement(student=student, badge=badge) for badge in badges]
        )
    return entry


def streak_for(student):
    today = timezone.localdate()
    dates = set(
        PointsTransaction.objects.filter(student=student)
        .annotate(
            date=TruncDate("earned_at"),
        )
        .order_by()
        .values_list("date", flat=True)
        .distinct()
    )
    day = today if today in dates else today - timedelta(days=1)
    streak = 0
    while day in dates:
        streak += 1
        day -= timedelta(days=1)
    return streak
