from django.shortcuts import render
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from django.utils import timezone
from .models import User, Progress, Task, UserTask
from .serializers import UserSerializer, ProgressSerializer, TaskSerializer, UserTaskSerializer

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                'user': UserSerializer(user).data,
                'token': token.key
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def login(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if user:
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                'user': UserSerializer(user).data,
                'token': token.key
            })
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

class ProgressViewSet(viewsets.ModelViewSet):
    serializer_class = ProgressSerializer
    permission_classes = [IsAuthenticated]
    queryset = Progress.objects.all()

    def get_queryset(self):
        return Progress.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def update_progress(self, request):
        avatar_type = request.data.get('avatar_type')
        progress_percentage = request.data.get('progress_percentage', 0)

        progress, created = Progress.objects.get_or_create(
            user=request.user,
            avatar_type=avatar_type,
            defaults={'progress_percentage': progress_percentage}
        )

        if not created:
            progress.progress_percentage = progress_percentage
            progress.save()

        # Update user total points based on progress
        total_progress = sum(p.progress_percentage for p in Progress.objects.filter(user=request.user))
        profile = request.user.userprofile
        profile.total_points = total_progress
        profile.save()

        return Response(ProgressSerializer(progress).data)

class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.filter(is_active=True)
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

class UserTaskViewSet(viewsets.ModelViewSet):
    serializer_class = UserTaskSerializer
    permission_classes = [IsAuthenticated]
    queryset = UserTask.objects.all()

    def get_queryset(self):
        return UserTask.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def complete_task(self, request):
        task_id = request.data.get('task_id')
        proof_url = request.data.get('proof_url', '')

        try:
            task = Task.objects.get(id=task_id)
            user_task, created = UserTask.objects.get_or_create(
                user=request.user,
                task=task,
                defaults={'completed': True, 'completed_at': timezone.now(), 'proof_url': proof_url}
            )

            if not created and not user_task.completed:
                user_task.completed = True
                user_task.completed_at = timezone.now()
                user_task.proof_url = proof_url
                user_task.save()

                # Award points
                profile = request.user.userprofile
                profile.total_points += task.points
                profile.save()

            return Response(UserTaskSerializer(user_task).data)
        except Task.DoesNotExist:
            return Response({'error': 'Task not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([AllowAny])
def leaderboard(request):
    top_users = User.objects.order_by('-userprofile__total_points')[:10]
    leaderboard_data = []
    rank = 1
    for user in top_users:
        leaderboard_data.append({
            'rank': rank,
            'username': user.username,
            'avatar': user.userprofile.avatar,
            'total_points': user.userprofile.total_points,
            'level': user.userprofile.level
        })
        rank += 1
    return Response(leaderboard_data)
