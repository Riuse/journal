from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator


class Homework(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    due_date = models.DateField(db_index=True)
    subject = models.ForeignKey("academics.Subject", on_delete=models.PROTECT, related_name="homeworks")
    class_group = models.ForeignKey("academics.ClassGroup", on_delete=models.CASCADE, related_name="homeworks")
    attachment = models.FileField(upload_to="homework/", null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["class_group", "due_date"])]

    def __str__(self) -> str:
        return self.title


class Grade(models.Model):
    value = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(2), MaxValueValidator(5)]
    )
    student = models.ForeignKey("users.CustomUser", on_delete=models.CASCADE, related_name="grades")
    subject = models.ForeignKey("academics.Subject", on_delete=models.PROTECT, related_name="grades")
    teacher = models.ForeignKey("users.CustomUser", on_delete=models.PROTECT, related_name="given_grades")
    date = models.DateField(db_index=True)
    comment = models.CharField(max_length=255, blank=True)

    class Meta:
        indexes = [models.Index(fields=["student", "subject", "date"])]

    def __str__(self) -> str:
        return f"{self.student} - {self.subject}: {self.value}"


class Attendance(models.Model):
    class Status(models.TextChoices):
        PRESENT = "present", "Присутствовал"
        ABSENT = "absent", "Отсутствовал"
        LATE = "late", "Опоздал"
        SICK = "sick", "Болел"

    student = models.ForeignKey("users.CustomUser", on_delete=models.CASCADE, related_name="attendance_records")
    lesson_date = models.DateField(db_index=True)
    subject = models.ForeignKey("academics.Subject", on_delete=models.PROTECT, related_name="attendance_records")
    status = models.CharField(max_length=20, choices=Status.choices, db_index=True)

    class Meta:
        unique_together = ("student", "lesson_date", "subject")
        indexes = [models.Index(fields=["student", "lesson_date"])]

    def __str__(self) -> str:
        return f"{self.student} - {self.lesson_date} - {self.status}"
