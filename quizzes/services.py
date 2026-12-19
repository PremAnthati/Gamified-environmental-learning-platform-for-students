from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError

from gamification.services import QUIZ_POINTS, award_points

from .models import Answer, Attempt, Quiz


@transaction.atomic
def grade_quiz(quiz, student, submission_key, answers):
    quiz = get_object_or_404(
        Quiz.objects.select_for_update(), pk=quiz.pk, published=True
    )
    previous = (
        Attempt.objects.prefetch_related("answers")
        .filter(student=student, quiz=quiz, submission_key=submission_key)
        .first()
    )
    submitted = {answer["question"]: answer["choice"] for answer in answers}
    if len(submitted) != len(answers):
        raise ValidationError({"answers": "Submit one answer per question."})
    if previous is not None:
        if submitted != {
            answer.question_id: answer.choice_id for answer in previous.answers.all()
        }:
            raise ValidationError(
                {"submission_key": "This key was used for different answers."}
            )
        return previous, False

    questions = list(quiz.questions.prefetch_related("choices"))
    if not questions or submitted.keys() != {question.pk for question in questions}:
        raise ValidationError({"answers": "Answer every question in this quiz."})
    decisions = []
    for question in questions:
        choices = {choice.pk: choice for choice in question.choices.all()}
        choice = choices.get(submitted[question.pk])
        if choice is None or sum(option.correct for option in choices.values()) != 1:
            raise ValidationError(
                {"answers": "An answer or question configuration is invalid."}
            )
        decisions.append(
            Answer(
                question=question,
                choice=choice,
                correct=choice.correct,
                explanation=question.explanation,
            )
        )

    correct = sum(answer.correct for answer in decisions)
    score = correct * 100 // len(questions)
    attempt = Attempt.objects.create(
        student=student,
        quiz=quiz,
        submission_key=submission_key,
        correct_count=correct,
        question_count=len(questions),
        score_percent=score,
        passed=score >= quiz.pass_percent,
    )
    for answer in decisions:
        answer.attempt = attempt
    Answer.objects.bulk_create(decisions)
    if attempt.passed:
        award_points(student, QUIZ_POINTS, quiz=quiz)
    return attempt, True
