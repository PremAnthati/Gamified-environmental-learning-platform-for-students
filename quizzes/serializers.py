from rest_framework import serializers

from .models import Answer, Attempt, Choice, Question, Quiz


class ChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ("id", "text")


class QuestionSerializer(serializers.ModelSerializer):
    choices = ChoiceSerializer(many=True)

    class Meta:
        model = Question
        fields = ("id", "prompt", "choices")


class QuizSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True)
    module_id = serializers.IntegerField()

    class Meta:
        model = Quiz
        fields = ("id", "title", "module_id", "pass_percent", "questions")


class AnswerInput(serializers.Serializer):
    question = serializers.IntegerField(min_value=1, max_value=2**63 - 1)
    choice = serializers.IntegerField(min_value=1, max_value=2**63 - 1)


class AttemptInput(serializers.Serializer):
    submission_key = serializers.UUIDField()
    answers = AnswerInput(many=True, allow_empty=False, max_length=100)


class AnswerResult(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ("question", "choice", "correct", "explanation")


class AttemptSerializer(serializers.ModelSerializer):
    answers = AnswerResult(many=True)

    class Meta:
        model = Attempt
        fields = (
            "id",
            "quiz",
            "correct_count",
            "question_count",
            "score_percent",
            "passed",
            "submitted_at",
            "answers",
        )
