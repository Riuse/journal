from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """Model in MVC terms (MVT): stores auth user data."""

    def __str__(self) -> str:
        return self.username


class UserProfile(models.Model):
    class Role(models.TextChoices):
        ADMIN = "admin", "Администратор"
        TEACHER = "teacher", "Преподаватель"
        STUDENT = "student", "Ученик"
        PARENT = "parent", "Родитель"

    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=Role.choices, db_index=True)
    student = models.ForeignKey(
        CustomUser,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="parent_links",
    )
    class_group = models.ForeignKey(
        "academics.ClassGroup",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="members",
    )
    subjects = models.ManyToManyField("academics.Subject", blank=True, related_name="teachers_profiles")

    class Meta:
        indexes = [models.Index(fields=["role", "class_group"])]

    def __str__(self) -> str:
        return f"{self.user.username} ({self.role})"
