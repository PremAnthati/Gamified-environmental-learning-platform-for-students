from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.CharField(max_length=20, choices=[
        ('earth', 'Earth'),
        ('water', 'Water'),
        ('fire', 'Fire'),
        ('air', 'Air'),
        ('ether', 'Ether'),
    ], default='earth')
    total_points = models.IntegerField(default=0)
    level = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.user.username}'s profile"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.userprofile.save()

class Progress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    avatar_type = models.CharField(max_length=20, choices=[
        ('earth', 'Earth'),
        ('water', 'Water'),
        ('fire', 'Fire'),
        ('air', 'Air'),
        ('ether', 'Ether'),
    ])
    progress_percentage = models.IntegerField(default=0)
    completed_tasks = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'avatar_type']

    def __str__(self):
        return f"{self.user.username} - {self.avatar_type} Progress"

class Task(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=[
        ('plantation', 'Plantation'),
        ('waste_management', 'Waste Management'),
        ('eco_craft', 'Eco Craft'),
        ('learning', 'Learning'),
    ])
    points = models.IntegerField(default=10)
    avatar_requirement = models.CharField(max_length=20, choices=[
        ('earth', 'Earth'),
        ('water', 'Water'),
        ('fire', 'Fire'),
        ('air', 'Air'),
        ('ether', 'Ether'),
    ], blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

class UserTask(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    task = models.ForeignKey(Task, on_delete=models.CASCADE)
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(blank=True, null=True)
    proof_url = models.URLField(blank=True, null=True)  # Changed from ImageField to URLField

    class Meta:
        unique_together = ['user', 'task']

    def __str__(self):
        return f"{self.user.username} - {self.task.title}"
