from django.db import models


class ClassGroup(models.Model):
    name = models.CharField(max_length=64, unique=True)
    study_year = models.PositiveIntegerField(db_index=True)
    curator = models.ForeignKey(
        "users.CustomUser", on_delete=models.PROTECT, related_name="curated_groups", null=True, blank=True
    )

    class Meta:
        indexes = [models.Index(fields=["study_year", "name"])]

    def __str__(self) -> str:
        return self.name


class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)
    teacher = models.ForeignKey("users.CustomUser", on_delete=models.PROTECT, related_name="subjects")

    def __str__(self) -> str:
        return self.name


class Schedule(models.Model):
    class Weekday(models.IntegerChoices):
        MONDAY = 1, "Понедельник"
        TUESDAY = 2, "Вторник"
        WEDNESDAY = 3, "Среда"
        THURSDAY = 4, "Четверг"
        FRIDAY = 5, "Пятница"
        SATURDAY = 6, "Суббота"

    weekday = models.PositiveSmallIntegerField(choices=Weekday.choices, db_index=True)
    start_time = models.TimeField(db_index=True)
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="schedule_items")
    class_group = models.ForeignKey(ClassGroup, on_delete=models.CASCADE, related_name="schedule_items")
    classroom = models.CharField(max_length=50)

    class Meta:
        ordering = ("weekday", "start_time")
        unique_together = ("weekday", "start_time", "class_group")
        indexes = [models.Index(fields=["class_group", "weekday"])]

    def __str__(self) -> str:
        return f"{self.class_group} - {self.subject} ({self.get_weekday_display()})"
