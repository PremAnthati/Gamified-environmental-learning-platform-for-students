from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .models import Lesson, Module
from .services import progress_data


class ProgressSerializer(serializers.Serializer):
    done = serializers.IntegerField()
    total = serializers.IntegerField()
    percent = serializers.IntegerField()
    complete = serializers.BooleanField()


class ModuleSerializer(serializers.ModelSerializer):
    progress = serializers.SerializerMethodField()

    class Meta:
        model = Module
        fields = (
            "id",
            "slug",
            "title",
            "summary",
            "objectives",
            "difficulty",
            "progress",
        )

    @extend_schema_field(ProgressSerializer)
    def get_progress(self, obj):
        return progress_data(obj)


class LessonSerializer(serializers.ModelSerializer):
    completed = serializers.BooleanField(read_only=True)

    class Meta:
        model = Lesson
        fields = ("id", "position", "title", "body", "completed")


class QuizSummarySerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField()


class ModuleDetailSerializer(ModuleSerializer):
    lessons = LessonSerializer(many=True)
    quizzes = QuizSummarySerializer(source="available_quizzes", many=True)

    class Meta(ModuleSerializer.Meta):
        fields = ModuleSerializer.Meta.fields + ("lessons", "quizzes")


class AssignmentSerializer(serializers.Serializer):
    classroom = serializers.IntegerField(min_value=1)
