from rest_framework.permissions import BasePermission

TEACHER_GROUP = "Teachers"


def role_for(user):
    if user.is_superuser:
        return "administrator"
    if user.groups.filter(name=TEACHER_GROUP).exists():
        return "teacher"
    return "student"


class IsEducator(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and role_for(request.user) in {
            "teacher",
            "administrator",
        }


class IsStudent(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and role_for(request.user) == "student"


class IsPlatformAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_superuser
