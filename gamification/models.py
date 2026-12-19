from django.conf import settings
from django.db import models
from django.db.models import Q


class PointsTransaction(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="points_transactions",
    )
    submission = models.OneToOneField(
        "challenges.Submission", null=True, blank=True, on_delete=models.PROTECT
    )
    quiz = models.ForeignKey(
        "quizzes.Quiz", null=True, blank=True, on_delete=models.PROTECT
    )
    points = models.PositiveSmallIntegerField()
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["student", "-earned_at"])]
        constraints = [
            models.CheckConstraint(
                condition=Q(points__gt=0), name="points_transaction_positive"
            ),
            models.CheckConstraint(
                condition=Q(submission__isnull=False, quiz__isnull=True)
                | Q(submission__isnull=True, quiz__isnull=False),
                name="points_single_source",
            ),
            models.UniqueConstraint(
                fields=["student", "quiz"],
                condition=Q(quiz__isnull=False),
                name="one_quiz_reward",
            ),
        ]


class Badge(models.Model):
    code = models.SlugField(unique=True)
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=250)
    points_required = models.PositiveIntegerField(unique=True)

    class Meta:
        ordering = ["points_required"]


class Achievement(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="earned_achievements",
    )
    badge = models.ForeignKey(Badge, on_delete=models.PROTECT)
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "badge"], name="one_achievement_per_badge"
            )
        ]
