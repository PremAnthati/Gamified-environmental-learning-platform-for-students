from io import BytesIO

import pytest
from django.contrib.auth.models import Group, User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from PIL import Image
from rest_framework.test import APIClient

from accounts.models import Account
from accounts.permissions import TEACHER_GROUP
from challenges.models import Challenge
from classrooms.models import Classroom, Membership
from learning.models import Lesson, Module, ModuleAssignment
from quizzes.models import Choice, Question, Quiz

PASSWORD = "Ridgewalk cactus practice 72!"


def client_for(user):
    client = APIClient()
    client.force_authenticate(user)
    return client


@pytest.fixture
def school(db):
    student = User.objects.create_user("learner", password=PASSWORD)
    other = User.objects.create_user("outsider")
    teacher = User.objects.create_user("teacher")
    outsider = User.objects.create_user("other-teacher")
    admin = User.objects.create_superuser("administrator", password=PASSWORD)
    group = Group.objects.create(name=TEACHER_GROUP)
    teacher.groups.add(group)
    outsider.groups.add(group)
    room = Classroom.objects.create(name="Field club", teacher=teacher)
    Membership.objects.create(classroom=room, student=student)
    Account.objects.create(
        user=student, email="learn@example.test", verified_at=timezone.now()
    )
    return {
        "student": student,
        "other": other,
        "teacher": teacher,
        "outsider": outsider,
        "admin": admin,
        "room": room,
        "client": client_for(student),
        "educator": client_for(teacher),
    }


@pytest.fixture
def learning_content(school):
    module = Module.objects.create(
        slug="wetland",
        title="Wetland ecology",
        summary="Local habitats",
        objectives="Describe a wetland",
        published=True,
        open_enrollment=False,
    )
    ModuleAssignment.objects.create(module=module, classroom=school["room"])
    lesson = Lesson.objects.create(
        module=module, position=1, title="Wetland habitats", body="Wetlands hold water."
    )
    quiz = Quiz.objects.create(module=module, title="Wetland check", published=True)
    question = Question.objects.create(
        quiz=quiz,
        position=1,
        prompt="Which habitat holds surface water?",
        explanation="Wetlands remain saturated for part or all of the year.",
    )
    right = Choice.objects.create(question=question, text="Wetland", correct=True)
    wrong = Choice.objects.create(question=question, text="Desert")
    return module, lesson, quiz, question, right, wrong


@pytest.fixture
def challenge(school):
    today = timezone.localdate()
    return Challenge.objects.create(
        creator=school["teacher"],
        classroom=school["room"],
        title="Count reusable cups",
        instructions="Record the count of reusable cups.",
        starts_on=today,
        ends_on=today,
        cadence=Challenge.Cadence.DAILY,
        reward=40,
    )


@pytest.fixture
def evidence_file():
    buffer = BytesIO()
    Image.new("RGB", (14, 10), (100, 120, 80)).save(buffer, format="PNG")
    return SimpleUploadedFile("count.png", buffer.getvalue(), content_type="image/png")
