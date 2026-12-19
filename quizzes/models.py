from django.conf import settings
from django.db import models
from django.db.models import F, Q


class Quiz(models.Model):
    module = models.ForeignKey(
        "learning.Module", on_delete=models.CASCADE, related_name="quizzes"
    )
    title = models.CharField(max_length=160)
    pass_percent = models.PositiveSmallIntegerField(default=70)
    published = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(pass_percent__range=(1, 100)),
                name="quiz_pass_percent_valid",
            )
        ]

    def __str__(self):
        return self.title


class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    position = models.PositiveSmallIntegerField()
    prompt = models.TextField()
    explanation = models.TextField()

    class Meta:
        ordering = ["position", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["quiz", "position"], name="unique_quiz_question_position"
            )
        ]

    def __str__(self):
        return self.prompt[:100]


class Choice(models.Model):
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name="choices"
    )
    text = models.CharField(max_length=300)
    correct = models.BooleanField(default=False)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["question"],
                condition=Q(correct=True),
                name="one_correct_choice",
            ),
        ]

    def __str__(self):
        return self.text


class Attempt(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.PROTECT, related_name="attempts")
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="quiz_attempts"
    )
    submission_key = models.UUIDField()
    correct_count = models.PositiveIntegerField()
    question_count = models.PositiveIntegerField()
    score_percent = models.PositiveSmallIntegerField()
    passed = models.BooleanField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["student", "-submitted_at"])]
        constraints = [
            models.UniqueConstraint(
                fields=["student", "quiz", "submission_key"],
                name="unique_quiz_submission_key",
            ),
            models.CheckConstraint(
                condition=Q(
                    question_count__gte=1,
                    correct_count__lte=F("question_count"),
                    score_percent__lte=100,
                ),
                name="attempt_score_valid",
            ),
        ]


class Answer(models.Model):
    attempt = models.ForeignKey(
        Attempt, on_delete=models.CASCADE, related_name="answers"
    )
    question = models.ForeignKey(Question, on_delete=models.PROTECT)
    choice = models.ForeignKey(Choice, on_delete=models.PROTECT)
    correct = models.BooleanField()
    explanation = models.TextField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["attempt", "question"], name="one_answer_per_attempt_question"
            )
        ]
