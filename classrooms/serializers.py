from rest_framework import serializers

from .models import Classroom, Membership


class ClassroomSerializer(serializers.ModelSerializer):
    teacher = serializers.CharField(source="teacher.username", read_only=True)

    class Meta:
        model = Classroom
        fields = ("id", "name", "teacher", "archived", "created_at")
        read_only_fields = ("created_at",)


class MembershipSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="student.username")

    class Meta:
        model = Membership
        fields = ("id", "username", "joined_at")
        read_only_fields = ("id", "joined_at")
