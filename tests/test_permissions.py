from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIRequestFactory

from apps.users.models import UserProfile
from apps.users.permissions import IsTeacherOrAdmin

User = get_user_model()


class PermissionTestCase(TestCase):
    def test_student_not_teacher_or_admin(self):
        user = User.objects.create_user(username="student", password="pass12345")
        UserProfile.objects.create(user=user, role=UserProfile.Role.STUDENT)
        request = APIRequestFactory().get("/api/grades/")
        request.user = user
        self.assertFalse(IsTeacherOrAdmin().has_permission(request, None))
