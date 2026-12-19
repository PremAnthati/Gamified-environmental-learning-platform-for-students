from datetime import timedelta

from django.db.models import Avg, Count, F, Q, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from api.models import UserTask
from challenges.models import Submission
from gamification.models import PointsTransaction
from gamification.services import LEVEL_POINTS, streak_for
from learning.models import Lesson, LessonCompletion
from learning.services import modules_for, with_progress
from quizzes.models import Attempt, Quiz


def activity_summary(students, *, classroom=None):
    submissions = Submission.objects.filter(student__in=students)
    reported = (
        UserTask.objects.filter(user__in=students).count() if classroom is None else 0
    )
    if classroom is not None:
        submissions = submissions.filter(challenge__classroom=classroom)
    submissions = submissions.aggregate(
        pending=Count("id", filter=Q(status=Submission.Status.PENDING)),
        verified=Count("id", filter=Q(status=Submission.Status.APPROVED)),
        rejected=Count("id", filter=Q(status=Submission.Status.REJECTED)),
    )
    return {"reported": reported, **submissions}


def overview(students, *, classroom=None):
    attempts = Attempt.objects.filter(student__in=students)
    points = PointsTransaction.objects.filter(student__in=students)
    if classroom is not None:
        attempts = attempts.filter(quiz__module__classrooms=classroom)
        points = points.filter(
            Q(quiz__module__classrooms=classroom)
            | Q(submission__challenge__classroom=classroom)
        )
    quizzes = attempts.aggregate(
        quizzes_attempted=Count("pk"),
        average_quiz_score=Avg("score_percent"),
    )
    cutoff = timezone.localdate() - timedelta(days=29)
    rows = (
        points.annotate(date=TruncDate("earned_at"))
        .filter(date__gte=cutoff)
        .values("date")
        .annotate(
            points=Sum("points"),
        )
        .order_by("date")
    )
    student_count = students.count()
    completion_rate = None
    if classroom is not None and student_count:
        lessons = Lesson.objects.filter(
            module__published=True, module__classrooms=classroom
        )
        quizzes_assigned = Quiz.objects.filter(
            published=True, module__published=True, module__classrooms=classroom
        )
        required = student_count * (lessons.count() + quizzes_assigned.count())
        if required:
            passed = (
                attempts.filter(passed=True, quiz__in=quizzes_assigned)
                .order_by()
                .values("student", "quiz")
                .distinct()
                .count()
            )
            read = LessonCompletion.objects.filter(
                student__in=students, lesson__in=lessons
            ).count()
            completion_rate = (passed + read) * 100 // required
    return {
        "students": student_count,
        "assigned_completion_rate": completion_rate,
        **quizzes,
        "activities": activity_summary(students, classroom=classroom),
        "points_by_day": list(rows),
    }


def student_dashboard(user, students):
    counts = with_progress(modules_for(user), user).aggregate(
        modules_available=Count("id"),
        modules_completed=Count(
            "id",
            filter=Q(lesson_count=F("lessons_done"), quiz_count=F("quizzes_done"))
            & (Q(lesson_count__gt=0) | Q(quiz_count__gt=0)),
        ),
    )
    points = PointsTransaction.objects.filter(student=user).aggregate(
        total=Sum("points", default=0)
    )["total"]
    return {
        **overview(students),
        **counts,
        "points": points,
        "level": 1 + points // LEVEL_POINTS,
        "streak": streak_for(user),
    }
