from rest_framework.permissions import BasePermission, SAFE_METHODS

from apps.users.models import UserProfile


def get_role(user) -> str | None:
    if not user.is_authenticated or not hasattr(user, "profile"):
        return None
    return user.profile.role


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        return get_role(request.user) == UserProfile.Role.ADMIN or request.user.is_superuser


class IsTeacherOrAdmin(BasePermission):
    def has_permission(self, request, view):
        role = get_role(request.user)
        return role in {UserProfile.Role.TEACHER, UserProfile.Role.ADMIN} or request.user.is_superuser


class IsReadOnlyStudentParentTeacher(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return request.user.is_authenticated
        role = get_role(request.user)
        return role in {UserProfile.Role.TEACHER, UserProfile.Role.ADMIN} or request.user.is_superuser
