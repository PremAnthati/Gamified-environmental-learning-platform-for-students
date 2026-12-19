from django.db.models import Count, Exists, OuterRef, Q

from classrooms.permissions import classrooms_for

from .models import Module, ModuleAssignment


def modules_for(user):
    modules = Module.objects.filter(published=True)
    if user.is_superuser:
        return modules
    assignments = ModuleAssignment.objects.filter(
        module_id=OuterRef("pk"), classroom__in=classrooms_for(user)
    )
    return modules.filter(Q(open_enrollment=True) | Exists(assignments))


def with_progress(modules, student):
    return modules.annotate(
        lesson_count=Count("lessons", distinct=True),
        lessons_done=Count(
            "lessons", filter=Q(lessons__completions__student=student), distinct=True
        ),
        quiz_count=Count("quizzes", filter=Q(quizzes__published=True), distinct=True),
        quizzes_done=Count(
            "quizzes",
            filter=Q(
                quizzes__published=True,
                quizzes__attempts__student=student,
                quizzes__attempts__passed=True,
            ),
            distinct=True,
        ),
    )


def progress_data(module):
    total = module.lesson_count + module.quiz_count
    done = module.lessons_done + module.quizzes_done
    return {
        "done": done,
        "total": total,
        "percent": (100 * done // total if total else 0),
        "complete": total > 0 and done == total,
    }
