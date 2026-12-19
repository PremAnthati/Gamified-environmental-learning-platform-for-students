from rest_framework import serializers


class PointDaySerializer(serializers.Serializer):
    date = serializers.DateField()
    points = serializers.IntegerField()


class ActivitySerializer(serializers.Serializer):
    reported = serializers.IntegerField()
    pending = serializers.IntegerField()
    verified = serializers.IntegerField()
    rejected = serializers.IntegerField()


class OverviewSerializer(serializers.Serializer):
    students = serializers.IntegerField()
    assigned_completion_rate = serializers.IntegerField(allow_null=True)
    quizzes_attempted = serializers.IntegerField()
    average_quiz_score = serializers.FloatField(allow_null=True)
    activities = ActivitySerializer()
    points_by_day = PointDaySerializer(many=True)


class StudentDashboardSerializer(OverviewSerializer):
    points = serializers.IntegerField()
    level = serializers.IntegerField()
    streak = serializers.IntegerField()
    modules_available = serializers.IntegerField()
    modules_completed = serializers.IntegerField()


class StudentSummarySerializer(serializers.Serializer):
    membership_id = serializers.IntegerField()
    username = serializers.CharField()
    lessons_completed = serializers.IntegerField()
    quizzes_passed = serializers.IntegerField()
    verified_activities = serializers.IntegerField()
    points = serializers.IntegerField()
