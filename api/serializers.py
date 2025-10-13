from rest_framework import serializers
from django.contrib.auth.models import User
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
            'password': {'write_only': True}
        }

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
        read_only_fields = ['user', 'created_at', 'updated_at']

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
        read_only_fields = ['user', 'completed_at']