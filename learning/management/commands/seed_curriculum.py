from django.core.management.base import BaseCommand
from django.db import transaction

from gamification.models import Badge
from learning.curriculum import CURRICULUM
from learning.models import Lesson, Module
from quizzes.models import Choice, Question, Quiz

BADGES = (
    (
        "first-steps",
        "First Steps",
        "Earn 20 points from a passed quiz or a verified activity.",
        20,
    ),
    (
        "field-learner",
        "Field Learner",
        "Earn 100 points through learning and verified activities.",
        100,
    ),
    (
        "earth-steward",
        "Earth Steward",
        "Earn 250 points through learning and verified activities.",
        250,
    ),
)


class Command(BaseCommand):
    help = "Install the six introductory modules and starter badge definitions."

    @transaction.atomic
    def handle(self, **options):
        created_count = 0
        for slug, title, summary, objectives, lessons, questions in CURRICULUM:
            module, created = Module.objects.get_or_create(
                slug=slug,
                defaults={
                    "title": title,
                    "summary": summary,
                    "objectives": "\n".join(objectives),
                    "published": True,
                    "open_enrollment": True,
                },
            )
            if not created:
                continue
            created_count += 1
            Lesson.objects.bulk_create(
                [
                    Lesson(module=module, position=position, title=title, body=body)
                    for position, (title, body) in enumerate(lessons, start=1)
                ]
            )
            quiz = Quiz.objects.create(
                module=module, title=f"{module.title} knowledge check", published=True
            )
            for position, (prompt, choices, correct, explanation) in enumerate(
                questions, start=1
            ):
                question = Question.objects.create(
                    quiz=quiz, position=position, prompt=prompt, explanation=explanation
                )
                Choice.objects.bulk_create(
                    [
                        Choice(question=question, text=text, correct=index == correct)
                        for index, text in enumerate(choices)
                    ]
                )

        for code, name, description, required in BADGES:
            Badge.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "description": description,
                    "points_required": required,
                },
            )
        self.stdout.write(
            self.style.SUCCESS(f"Installed {created_count} new module(s).")
        )
