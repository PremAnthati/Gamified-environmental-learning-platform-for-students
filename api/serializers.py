from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from .models import UserProfile, Progress, Task, UserTask

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['avatar', 'total_points', 'level']

class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(source='userprofile', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'profile', 'password']
        extra_kwargs = {
            'password': {'write_only': True, 'trim_whitespace': False}
        }

    def validate(self, attrs):
        validate_password(
            attrs["password"],
            User(**{key: value for key, value in attrs.items() if key != "password"}),
        )
        return attrs

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

class ProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Progress
        fields = ['id', 'user', 'avatar_type', 'progress_percentage', 'completed_tasks', 'created_at', 'updated_at']
        read_only_fields = fields

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'category', 'points', 'avatar_requirement', 'is_active']

class UserTaskSerializer(serializers.ModelSerializer):
    task_title = serializers.CharField(source='task.title', read_only=True)
    task_description = serializers.CharField(source='task.description', read_only=True)
    task_points = serializers.IntegerField(source='task.points', read_only=True)

    class Meta:
        model = UserTask
        fields = ['id', 'user', 'task', 'task_title', 'task_description', 'task_points', 'completed', 'completed_at', 'proof_url']
        read_only_fields = fields

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(trim_whitespace=False, max_length=4096)


class AvatarSerializer(serializers.Serializer):
    avatar = serializers.ChoiceField(choices=UserProfile._meta.get_field("avatar").choices)


class TaskSubmissionSerializer(serializers.Serializer):
    task_id = serializers.IntegerField(min_value=1, max_value=2**63 - 1)
    proof_url = serializers.URLField(max_length=200, required=False, allow_blank=True)

    def validate_proof_url(self, value):
        if value and not value.lower().startswith(("https://", "http://")):
            raise serializers.ValidationError("Use an HTTP or HTTPS link.")
        return value
