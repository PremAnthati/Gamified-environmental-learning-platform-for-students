from rest_framework import serializers

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    challenge = serializers.CharField(source="review.submission.challenge.title")
    decision = serializers.CharField(source="review.decision")
    remarks = serializers.CharField(source="review.remarks")
    submission = serializers.IntegerField(source="review.submission_id")

    class Meta:
        model = Notification
        fields = (
            "id",
            "challenge",
            "decision",
            "remarks",
            "submission",
            "created_at",
            "read_at",
        )
