import os
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import Account
from accounts.permissions import TEACHER_GROUP
from challenges.models import Challenge
from classrooms.models import Classroom, Membership

User = get_user_model()


class Command(BaseCommand):
    help = "Create isolated demo users, a classroom and an environmental challenge in development."

    @transaction.atomic
    def handle(self, **options):
        if not settings.DEBUG:
            raise CommandError(
                "Demo accounts can only be created with development settings."
            )
        password = os.environ.get("PRAKRUTHI_DEMO_PASSWORD")
        if not password:
            raise CommandError(
                "Set PRAKRUTHI_DEMO_PASSWORD to a strong local test password."
            )
        validate_password(password)
        names = ("demo-student", "demo-teacher", "demo-admin")
        if User.objects.filter(username__in=names).exists():
            raise CommandError(
                "A demo username already exists. Existing accounts were preserved."
            )
        student, teacher, administrator = [
            User.objects.create_user(
                name, password=password, email=f"{name}@example.test"
            )
            for name in names
        ]
        Account.objects.bulk_create(
            [
                Account(user=user, email=user.email, verified_at=timezone.now())
                for user in (student, teacher, administrator)
            ]
        )
        teacher.groups.add(Group.objects.get_or_create(name=TEACHER_GROUP)[0])
        administrator.is_staff = administrator.is_superuser = True
        administrator.save(update_fields=["is_staff", "is_superuser"])
        room = Classroom.objects.create(name="Field Notes Studio", teacher=teacher)
        Membership.objects.create(classroom=room, student=student)
        today = timezone.localdate()
        Challenge.objects.create(
            creator=teacher,
            classroom=room,
            title="Track reusable containers",
            instructions="Keep a tally of reusable containers used in one lunch period. Submit a photo of your tally without names or faces.",
            reward=40,
            cadence=Challenge.Cadence.WEEKLY,
            starts_on=today,
            ends_on=today + timedelta(days=90),
        )
        self.stdout.write(
            self.style.SUCCESS("Created demo-student, demo-teacher and demo-admin.")
        )
