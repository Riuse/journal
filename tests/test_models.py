from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.academics.models import ClassGroup, Subject
from apps.diary.models import Grade
from apps.users.models import UserProfile

User = get_user_model()


class ModelsTestCase(TestCase):
    def test_profile_creation(self):
        user = User.objects.create_user(username="student1", password="pass12345")
        profile = UserProfile.objects.create(user=user, role=UserProfile.Role.STUDENT)
        self.assertEqual(profile.role, UserProfile.Role.STUDENT)

    def test_grade_creation(self):
        teacher = User.objects.create_user(username="teacher1", password="pass12345")
        student = User.objects.create_user(username="student2", password="pass12345")
        group = ClassGroup.objects.create(name="10A", study_year=2026, curator=teacher)
        subject = Subject.objects.create(name="Math", teacher=teacher)
        UserProfile.objects.create(user=student, role=UserProfile.Role.STUDENT, class_group=group)
        grade = Grade.objects.create(value=5, student=student, subject=subject, teacher=teacher, date="2026-05-07")
        self.assertEqual(grade.value, 5)
