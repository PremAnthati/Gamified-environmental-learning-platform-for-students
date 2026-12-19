from django.conf import settings
from django.db import models
from django.db.models import F, Q


class Challenge(models.Model):
    class Cadence(models.TextChoices):
        ONCE = "once", "One-time"
        DAILY = "daily", "Daily"
        WEEKLY = "weekly", "Weekly"

    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_challenges",
    )
    classroom = models.ForeignKey(
        "classrooms.Classroom", on_delete=models.PROTECT, null=True, blank=True
    )
    title = models.CharField(max_length=160)
    instructions = models.TextField()
    reward = models.PositiveSmallIntegerField()
    cadence = models.CharField(max_length=8, choices=Cadence, default=Cadence.ONCE)
    starts_on = models.DateField()
    ends_on = models.DateField()
    published = models.BooleanField(default=True)

    class Meta:
        indexes = [models.Index(fields=["published", "ends_on"])]
        constraints = [
            models.CheckConstraint(
                condition=Q(ends_on__gte=F("starts_on")), name="challenge_date_order"
            ),
            models.CheckConstraint(
                condition=Q(reward__range=(1, 500)), name="challenge_reward_range"
            ),
        ]

    def __str__(self):
        return self.title


class Submission(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    challenge = models.ForeignKey(
        Challenge, on_delete=models.PROTECT, related_name="submissions"
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="challenge_submissions",
    )
    period_start = models.DateField()
    notes = models.CharField(max_length=1500, blank=True)
    reward = models.PositiveSmallIntegerField()
    status = models.CharField(max_length=8, choices=Status, default=Status.PENDING)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["status", "-submitted_at"]),
            models.Index(fields=["student", "-submitted_at"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["challenge", "student", "period_start"],
                name="unique_challenge_period_submission",
            ),
            models.CheckConstraint(
                condition=Q(status__in=["pending", "approved", "rejected"]),
                name="submission_status_valid",
            ),
            models.CheckConstraint(
                condition=Q(reward__range=(1, 500)), name="submission_reward_range"
            ),
        ]


class Evidence(models.Model):
    submission = models.OneToOneField(
        Submission, on_delete=models.CASCADE, related_name="evidence"
    )
    image = models.BinaryField(editable=False)


class Review(models.Model):
    submission = models.OneToOneField(
        Submission, on_delete=models.CASCADE, related_name="review"
    )
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    decision = models.CharField(
        max_length=8,
        choices=[
            (Submission.Status.APPROVED, "Approved"),
            (Submission.Status.REJECTED, "Rejected"),
        ],
    )
    remarks = models.CharField(max_length=1000, blank=True)
    reviewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(decision__in=["approved", "rejected"]),
                name="review_decision_valid",
            )
        ]
