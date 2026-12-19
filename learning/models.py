from django.conf import settings
from django.db import models


class Module(models.Model):
    class Difficulty(models.TextChoices):
        INTRODUCTORY = "introductory", "Introductory"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=160)
    summary = models.TextField()
    objectives = models.TextField(help_text="One objective per line")
    difficulty = models.CharField(
        max_length=16, choices=Difficulty, default=Difficulty.INTRODUCTORY
    )
    published = models.BooleanField(default=False)
    open_enrollment = models.BooleanField(default=True)
    classrooms = models.ManyToManyField(
        "classrooms.Classroom", through="ModuleAssignment", related_name="modules"
    )

    def __str__(self):
        return self.title


class ModuleAssignment(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE)
    classroom = models.ForeignKey("classrooms.Classroom", on_delete=models.CASCADE)
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["module", "classroom"], name="unique_module_assignment"
            )
        ]


class Lesson(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="lessons")
    position = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=160)
    body = models.TextField()

    class Meta:
        ordering = ["position", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["module", "position"], name="unique_lesson_position"
            )
        ]

    def __str__(self):
        return self.title


class LessonCompletion(models.Model):
    lesson = models.ForeignKey(
        Lesson, on_delete=models.PROTECT, related_name="completions"
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lesson_completions",
    )
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "lesson"], name="unique_lesson_completion"
            )
        ]
