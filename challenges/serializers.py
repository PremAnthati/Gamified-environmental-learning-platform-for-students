from rest_framework import serializers

from classrooms.permissions import classrooms_for

from .models import Challenge, Review, Submission


class ChallengeSerializer(serializers.ModelSerializer):
    reward = serializers.IntegerField(min_value=1, max_value=500)

    class Meta:
        model = Challenge
        fields = (
            "id",
            "classroom",
            "title",
            "instructions",
            "reward",
            "cadence",
            "starts_on",
            "ends_on",
            "published",
        )

    def validate(self, attrs):
        user = self.context["request"].user
        room = attrs.get("classroom", getattr(self.instance, "classroom", None))
        if room is None and not user.is_superuser:
            raise serializers.ValidationError(
                {"classroom": "Choose one of your classrooms."}
            )
        if (
            room is not None
            and not classrooms_for(user).filter(pk=room.pk, archived=False).exists()
        ):
            raise serializers.ValidationError(
                {"classroom": "Choose an active classroom you manage."}
            )
        start = attrs.get("starts_on", getattr(self.instance, "starts_on", None))
        end = attrs.get("ends_on", getattr(self.instance, "ends_on", None))
        if start is not None and end is not None and end < start:
            raise serializers.ValidationError(
                {"ends_on": "End date must be on or after the start date."}
            )
        return attrs


class SubmissionInput(serializers.Serializer):
    evidence = serializers.FileField()
    notes = serializers.CharField(max_length=1500, allow_blank=True, default="")


class DecisionInput(serializers.Serializer):
    decision = serializers.ChoiceField(
        choices=[Submission.Status.APPROVED, Submission.Status.REJECTED]
    )
    remarks = serializers.CharField(max_length=1000, allow_blank=True, default="")


class ReviewSerializer(serializers.ModelSerializer):
    reviewer = serializers.CharField(source="reviewer.username")

    class Meta:
        model = Review
        fields = ("reviewer", "decision", "remarks", "reviewed_at")


class SubmissionSerializer(serializers.ModelSerializer):
    student = serializers.CharField(source="student.username")
    challenge_title = serializers.CharField(source="challenge.title")
    review = ReviewSerializer(allow_null=True)

    class Meta:
        model = Submission
        fields = (
            "id",
            "challenge",
            "challenge_title",
            "student",
            "notes",
            "period_start",
            "status",
            "reward",
            "submitted_at",
            "review",
        )
