from django.db.models import Q

from accounts.permissions import role_for

from .models import Classroom


def classrooms_for(user):
    if user.is_superuser:
        return Classroom.objects.all()
    if role_for(user) == "teacher":
        return Classroom.objects.filter(teacher=user)
    return Classroom.objects.filter(students=user, archived=False)


def available_to(user, field="classroom"):
    if user.is_superuser:
        return Q()
    return Q(**{f"{field}__isnull": True}) | Q(**{f"{field}__in": classrooms_for(user)})
