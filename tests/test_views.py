from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.users.models import UserProfile

User = get_user_model()


class ViewsTestCase(TestCase):
    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_dashboard_ok(self):
        user = User.objects.create_user(username="s1", password="pass12345")
        UserProfile.objects.create(user=user, role=UserProfile.Role.STUDENT)
        self.client.login(username="s1", password="pass12345")
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
