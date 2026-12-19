from rest_framework import serializers

from .models import Achievement, PointsTransaction


class RankSerializer(serializers.Serializer):
    rank = serializers.IntegerField()
    username = serializers.CharField()
    points = serializers.IntegerField()
    level = serializers.IntegerField()


class BadgeSerializer(serializers.Serializer):
    code = serializers.SlugField()
    name = serializers.CharField()
    description = serializers.CharField()
    points_required = serializers.IntegerField()
    earned_at = serializers.DateTimeField(allow_null=True)


class AchievementSerializer(serializers.ModelSerializer):
    badge = serializers.CharField(source="badge.name")

    class Meta:
        model = Achievement
        fields = ("badge", "earned_at")


class PointsSerializer(serializers.ModelSerializer):
    class Meta:
        model = PointsTransaction
        fields = ("id", "points", "quiz", "submission", "earned_at")
