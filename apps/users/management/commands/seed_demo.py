from datetime import date, time, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.academics.models import ClassGroup, Schedule, Subject
from apps.diary.models import Attendance, Grade, Homework
from apps.users.models import UserProfile

User = get_user_model()


class Command(BaseCommand):
    help = "Create demo users and school data for presentation."

    def handle(self, *args, **options):
        admin = self._create_user("admin_demo", "Demo12345!", True, True)
        teacher_math = self._create_user("teacher_math", "Demo12345!")
        teacher_physics = self._create_user("teacher_physics", "Demo12345!")
        teacher_lit = self._create_user("teacher_lit", "Demo12345!")
        student = self._create_user("student_demo", "Demo12345!")
        parent = self._create_user("parent_demo", "Demo12345!")

        class_group, _ = ClassGroup.objects.get_or_create(
            name="10A",
            defaults={"study_year": date.today().year, "curator": teacher_math},
        )
        if class_group.curator_id != teacher_math.id:
            class_group.curator = teacher_math
            class_group.save(update_fields=["curator"])

        math, _ = Subject.objects.get_or_create(name="Математика", defaults={"teacher": teacher_math})
        physics, _ = Subject.objects.get_or_create(name="Физика", defaults={"teacher": teacher_physics})
        literature, _ = Subject.objects.get_or_create(name="Литература", defaults={"teacher": teacher_lit})
        history, _ = Subject.objects.get_or_create(name="История", defaults={"teacher": teacher_lit})
        informatics, _ = Subject.objects.get_or_create(name="Информатика", defaults={"teacher": teacher_math})

        if math.teacher_id != teacher_math.id:
            math.teacher = teacher_math
            math.save(update_fields=["teacher"])
        if physics.teacher_id != teacher_physics.id:
            physics.teacher = teacher_physics
            physics.save(update_fields=["teacher"])
        if literature.teacher_id != teacher_lit.id:
            literature.teacher = teacher_lit
            literature.save(update_fields=["teacher"])
        if history.teacher_id != teacher_lit.id:
            history.teacher = teacher_lit
            history.save(update_fields=["teacher"])
        if informatics.teacher_id != teacher_math.id:
            informatics.teacher = teacher_math
            informatics.save(update_fields=["teacher"])

        self._upsert_profile(admin, UserProfile.Role.ADMIN)
        self._upsert_profile(
            teacher_math,
            UserProfile.Role.TEACHER,
            class_group=class_group,
            subjects=[math, informatics],
        )
        self._upsert_profile(teacher_physics, UserProfile.Role.TEACHER, class_group=class_group, subjects=[physics])
        self._upsert_profile(teacher_lit, UserProfile.Role.TEACHER, class_group=class_group, subjects=[literature, history])
        self._upsert_profile(student, UserProfile.Role.STUDENT, class_group=class_group)
        self._upsert_profile(parent, UserProfile.Role.PARENT, student=student)

        self._seed_schedule(class_group, math, physics, literature, history, informatics)
        self._seed_homework(class_group, math, physics, literature)
        self._seed_grades(student, teacher_math, teacher_physics, math, physics)
        self._seed_attendance(student, math, physics, literature)

        self.stdout.write(self.style.SUCCESS("Demo data created successfully."))
        self.stdout.write("Credentials:")
        self.stdout.write("admin_demo / Demo12345!")
        self.stdout.write("teacher_math / Demo12345!")
        self.stdout.write("teacher_physics / Demo12345!")
        self.stdout.write("teacher_lit / Demo12345!")
        self.stdout.write("student_demo / Demo12345!")
        self.stdout.write("parent_demo / Demo12345!")

    def _create_user(self, username: str, password: str, is_staff: bool = False, is_superuser: bool = False):
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": f"{username}@example.com",
                "is_staff": is_staff,
                "is_superuser": is_superuser,
            },
        )
        if created:
            user.set_password(password)
            user.save()
        return user

    def _upsert_profile(self, user, role: str, class_group=None, student=None, subjects=None):
        profile, _ = UserProfile.objects.get_or_create(user=user, defaults={"role": role})
        profile.role = role
        profile.class_group = class_group
        profile.student = student
        profile.save()
        if subjects is not None:
            profile.subjects.set(subjects)

    def _seed_schedule(
        self,
        class_group: ClassGroup,
        math: Subject,
        physics: Subject,
        literature: Subject,
        history: Subject,
        informatics: Subject,
    ):
        slots = [
            (Schedule.Weekday.MONDAY, time(9, 0), math, "101"),
            (Schedule.Weekday.MONDAY, time(10, 0), literature, "204"),
            (Schedule.Weekday.TUESDAY, time(9, 0), physics, "202"),
            (Schedule.Weekday.TUESDAY, time(10, 0), history, "204"),
            (Schedule.Weekday.WEDNESDAY, time(9, 0), informatics, "305"),
            (Schedule.Weekday.WEDNESDAY, time(10, 0), math, "101"),
            (Schedule.Weekday.THURSDAY, time(9, 0), physics, "202"),
            (Schedule.Weekday.THURSDAY, time(10, 0), literature, "204"),
            (Schedule.Weekday.FRIDAY, time(9, 0), history, "204"),
            (Schedule.Weekday.FRIDAY, time(10, 0), informatics, "305"),
        ]
        for weekday, lesson_time, subject, classroom in slots:
            Schedule.objects.get_or_create(
                weekday=weekday,
                start_time=lesson_time,
                class_group=class_group,
                defaults={"subject": subject, "classroom": classroom},
            )

    def _seed_homework(self, class_group: ClassGroup, math: Subject, physics: Subject, literature: Subject):
        Homework.objects.get_or_create(
            title="Алгебра: квадратные уравнения",
            class_group=class_group,
            subject=math,
            defaults={
                "description": "Решить задачи №1-10 из учебника.",
                "due_date": date.today() + timedelta(days=2),
            },
        )
        Homework.objects.get_or_create(
            title="Физика: законы Ньютона",
            class_group=class_group,
            subject=physics,
            defaults={
                "description": "Подготовить конспект по 3 законам Ньютона.",
                "due_date": date.today() + timedelta(days=3),
            },
        )
        Homework.objects.get_or_create(
            title="Литература: анализ произведения",
            class_group=class_group,
            subject=literature,
            defaults={
                "description": "Написать мини-эссе по прочитанному рассказу.",
                "due_date": date.today() + timedelta(days=4),
            },
        )

    def _seed_grades(self, student, teacher_math, teacher_physics, math: Subject, physics: Subject):
        Grade.objects.get_or_create(
            student=student,
            subject=math,
            teacher=teacher_math,
            date=date.today() - timedelta(days=1),
            defaults={"value": 5, "comment": "Отличная работа на уроке"},
        )
        Grade.objects.get_or_create(
            student=student,
            subject=physics,
            teacher=teacher_physics,
            date=date.today(),
            defaults={"value": 4, "comment": "Хороший ответ у доски"},
        )

    def _seed_attendance(self, student, math: Subject, physics: Subject, literature: Subject):
        Attendance.objects.get_or_create(
            student=student,
            subject=math,
            lesson_date=date.today() - timedelta(days=1),
            defaults={"status": Attendance.Status.PRESENT},
        )
        Attendance.objects.get_or_create(
            student=student,
            subject=physics,
            lesson_date=date.today(),
            defaults={"status": Attendance.Status.LATE},
        )
        Attendance.objects.get_or_create(
            student=student,
            subject=literature,
            lesson_date=date.today() - timedelta(days=2),
            defaults={"status": Attendance.Status.PRESENT},
        )
