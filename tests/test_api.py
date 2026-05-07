from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.academics.models import Subject
from apps.diary.models import Grade
from apps.users.models import UserProfile

User = get_user_model()


class ApiTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.teacher = User.objects.create_user(username="teacher", password="pass12345")
        self.student = User.objects.create_user(username="student", password="pass12345")
        UserProfile.objects.create(user=self.teacher, role=UserProfile.Role.TEACHER)
        UserProfile.objects.create(user=self.student, role=UserProfile.Role.STUDENT)
        self.subject = Subject.objects.create(name="Physics", teacher=self.teacher)
        Grade.objects.create(value=4, student=self.student, subject=self.subject, teacher=self.teacher, date="2026-05-07")

    def test_student_can_read_grades(self):
        self.client.force_authenticate(self.student)
        response = self.client.get("/api/grades/")
        self.assertEqual(response.status_code, 200)

    def test_student_cannot_create_grade(self):
        self.client.force_authenticate(self.student)
        response = self.client.post(
            "/api/grades/",
            {"value": 5, "student": self.student.id, "subject": self.subject.id, "date": "2026-05-08"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)
