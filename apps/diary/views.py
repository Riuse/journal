from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.utils import timezone
from django.shortcuts import redirect, render
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied as ApiPermissionDenied
from rest_framework.viewsets import ModelViewSet

from apps.academics.models import Subject
from apps.diary.forms import AttendanceForm, GradeForm, HomeworkForm
from apps.diary.models import Attendance, Grade, Homework
from apps.diary.serializers import AttendanceSerializer, GradeSerializer, HomeworkSerializer
from apps.users.models import UserProfile
from apps.users.permissions import IsReadOnlyStudentParentTeacher


def _profile(user):
    return user.profile if hasattr(user, "profile") else None


def _for_student_or_parent(qs, user, student_field="student"):
    profile = _profile(user)
    if not profile:
        return qs.none()
    if profile.role == UserProfile.Role.STUDENT:
        return qs.filter(**{student_field: user})
    if profile.role == UserProfile.Role.PARENT and profile.student_id:
        return qs.filter(**{student_field + "_id": profile.student_id})
    return qs


def _is_teacher_or_admin(user) -> bool:
    profile = _profile(user)
    if user.is_superuser:
        return True
    return bool(profile and profile.role in {UserProfile.Role.TEACHER, UserProfile.Role.ADMIN})


def _teacher_subject_ids(user):
    subject_ids = set(user.subjects.values_list("id", flat=True))
    if hasattr(user, "profile"):
        subject_ids.update(user.profile.subjects.values_list("id", flat=True))
    return subject_ids


def _teacher_subjects_qs(user):
    return Subject.objects.filter(id__in=_teacher_subject_ids(user))


def _is_student_user(user) -> bool:
    profile = _profile(user)
    return bool(profile and profile.role == UserProfile.Role.STUDENT)


@login_required
def grade_list_view(request):
    qs = Grade.objects.select_related("student", "subject", "teacher")
    profile = _profile(request.user)
    if profile and profile.role == UserProfile.Role.TEACHER:
        qs = qs.filter(teacher=request.user)
    elif profile and profile.role in {UserProfile.Role.STUDENT, UserProfile.Role.PARENT}:
        qs = _for_student_or_parent(qs, request.user)
    return render(
        request,
        "diary/grade_list.html",
        {"grades": qs, "can_manage": _is_teacher_or_admin(request.user)},
    )


@login_required
def homework_list_view(request):
    qs = Homework.objects.select_related("subject", "class_group")
    profile = _profile(request.user)
    if profile and profile.role == UserProfile.Role.TEACHER:
        qs = qs.filter(subject_id__in=_teacher_subject_ids(request.user))
    elif profile and profile.class_group_id:
        qs = qs.filter(class_group_id=profile.class_group_id)
    return render(
        request,
        "diary/homework_list.html",
        {"homeworks": qs, "can_manage": _is_teacher_or_admin(request.user)},
    )


@login_required
def attendance_list_view(request):
    qs = Attendance.objects.select_related("student", "subject")
    profile = _profile(request.user)
    if profile and profile.role == UserProfile.Role.TEACHER:
        qs = qs.filter(subject__teacher=request.user)
    elif profile and profile.role in {UserProfile.Role.STUDENT, UserProfile.Role.PARENT}:
        qs = _for_student_or_parent(qs, request.user)
    return render(
        request,
        "diary/attendance_list.html",
        {"attendance_records": qs, "can_manage": _is_teacher_or_admin(request.user)},
    )


@login_required
def grade_create_view(request):
    if not _is_teacher_or_admin(request.user):
        raise PermissionDenied("Недостаточно прав.")
    form = GradeForm(request.POST or None)
    if hasattr(request.user, "profile") and request.user.profile.role == UserProfile.Role.TEACHER:
        form.fields["subject"].queryset = _teacher_subjects_qs(request.user)
    if request.method == "GET":
        form.initial["date"] = timezone.localdate()
    if request.method == "POST" and form.is_valid():
        grade = form.save(commit=False)
        grade.teacher = request.user
        if not _is_student_user(grade.student):
            form.add_error("student", "Оценку можно выставлять только ученику.")
            return render(request, "diary/form.html", {"form": form, "title": "Новая оценка"})
        if hasattr(request.user, "profile") and request.user.profile.role == UserProfile.Role.TEACHER:
            if grade.subject_id not in _teacher_subject_ids(request.user):
                raise PermissionDenied("Нельзя выставлять оценки по чужому предмету.")
        grade.save()
        return redirect("diary:grade-list")
    return render(request, "diary/form.html", {"form": form, "title": "Новая оценка"})


@login_required
def grade_update_view(request, pk):
    grade = Grade.objects.select_related("teacher", "student", "subject").get(pk=pk)
    if not _is_teacher_or_admin(request.user):
        raise PermissionDenied("Недостаточно прав.")
    if hasattr(request.user, "profile") and request.user.profile.role == UserProfile.Role.TEACHER:
        if grade.teacher_id != request.user.id:
            raise PermissionDenied("Можно менять только свои оценки.")
    form = GradeForm(request.POST or None, instance=grade)
    if hasattr(request.user, "profile") and request.user.profile.role == UserProfile.Role.TEACHER:
        form.fields["subject"].queryset = _teacher_subjects_qs(request.user)
    if request.method == "POST" and form.is_valid():
        updated = form.save(commit=False)
        updated.teacher = grade.teacher
        if not _is_student_user(updated.student):
            form.add_error("student", "Оценку можно выставлять только ученику.")
            return render(request, "diary/form.html", {"form": form, "title": "Изменить оценку"})
        if hasattr(request.user, "profile") and request.user.profile.role == UserProfile.Role.TEACHER:
            if updated.subject_id not in _teacher_subject_ids(request.user):
                raise PermissionDenied("Нельзя ставить оценку по чужому предмету.")
        updated.save()
        return redirect("diary:grade-list")
    return render(request, "diary/form.html", {"form": form, "title": "Изменить оценку"})


@login_required
def attendance_create_view(request):
    if not _is_teacher_or_admin(request.user):
        raise PermissionDenied("Недостаточно прав.")
    form = AttendanceForm(request.POST or None)
    if hasattr(request.user, "profile") and request.user.profile.role == UserProfile.Role.TEACHER:
        form.fields["subject"].queryset = _teacher_subjects_qs(request.user)
    if request.method == "GET":
        form.initial["lesson_date"] = timezone.localdate()
    if request.method == "POST" and form.is_valid():
        attendance = form.save(commit=False)
        if not _is_student_user(attendance.student):
            form.add_error("student", "Посещаемость отмечается только для ученика.")
            return render(request, "diary/form.html", {"form": form, "title": "Новая отметка посещаемости"})
        if hasattr(request.user, "profile") and request.user.profile.role == UserProfile.Role.TEACHER:
            if attendance.subject_id not in _teacher_subject_ids(request.user):
                raise PermissionDenied("Нельзя отмечать посещаемость по чужому предмету.")
        attendance.save()
        return redirect("diary:attendance-list")
    return render(request, "diary/form.html", {"form": form, "title": "Новая отметка посещаемости"})


@login_required
def homework_create_view(request):
    if not _is_teacher_or_admin(request.user):
        raise PermissionDenied("Недостаточно прав.")
    form = HomeworkForm(request.POST or None, request.FILES or None)
    if request.method == "GET":
        form.initial["due_date"] = timezone.localdate()
    if hasattr(request.user, "profile") and request.user.profile.role == UserProfile.Role.TEACHER:
        form.fields["subject"].queryset = _teacher_subjects_qs(request.user)
    if request.method == "POST" and form.is_valid():
        hw = form.save(commit=False)
        if hasattr(request.user, "profile") and request.user.profile.role == UserProfile.Role.TEACHER:
            if hw.subject_id not in _teacher_subject_ids(request.user):
                raise PermissionDenied("Нельзя задавать ДЗ по чужому предмету.")
        hw.save()
        return redirect("diary:homework-list")
    return render(request, "diary/form.html", {"form": form, "title": "Новое домашнее задание"})


class HomeworkViewSet(ModelViewSet):
    serializer_class = HomeworkSerializer
    permission_classes = [IsAuthenticated, IsReadOnlyStudentParentTeacher]
    queryset = Homework.objects.select_related("subject", "class_group")
    filterset_fields = ["class_group", "subject", "due_date"]
    search_fields = ["title", "description"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        profile = _profile(user)
        if user.is_superuser:
            return qs
        if not profile:
            return qs.none()
        if profile.role == UserProfile.Role.TEACHER:
            return qs.filter(subject_id__in=_teacher_subject_ids(user))
        if profile.role == UserProfile.Role.STUDENT and profile.class_group_id:
            return qs.filter(class_group_id=profile.class_group_id)
        if profile.role == UserProfile.Role.PARENT and profile.student_id:
            student_profile = getattr(profile.student, "profile", None)
            if student_profile and student_profile.class_group_id:
                return qs.filter(class_group_id=student_profile.class_group_id)
        return qs

    def perform_create(self, serializer):
        user = self.request.user
        profile = _profile(user)
        subject = serializer.validated_data["subject"]
        if profile and profile.role == UserProfile.Role.TEACHER and subject.id not in _teacher_subject_ids(user):
            raise ApiPermissionDenied("Нельзя создавать ДЗ по чужому предмету.")
        serializer.save()


class GradeViewSet(ModelViewSet):
    serializer_class = GradeSerializer
    permission_classes = [IsAuthenticated, IsReadOnlyStudentParentTeacher]
    queryset = Grade.objects.select_related("student", "subject", "teacher")
    filterset_fields = ["student", "subject", "date"]
    search_fields = ["comment"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        profile = _profile(user)
        if user.is_superuser:
            return qs
        if not profile:
            return qs.none()
        if profile.role == UserProfile.Role.TEACHER:
            return qs.filter(subject_id__in=_teacher_subject_ids(user))
        if profile.role in {UserProfile.Role.STUDENT, UserProfile.Role.PARENT}:
            return _for_student_or_parent(qs, user)
        return qs

    def perform_create(self, serializer):
        user = self.request.user
        profile = _profile(user)
        subject = serializer.validated_data["subject"]
        if profile and profile.role == UserProfile.Role.TEACHER and subject.id not in _teacher_subject_ids(user):
            raise ApiPermissionDenied("Нельзя выставлять оценки по чужому предмету.")
        student = serializer.validated_data["student"]
        if not _is_student_user(student):
            raise ApiPermissionDenied("Оценку можно выставлять только ученику.")
        serializer.save(teacher=user)


class AttendanceViewSet(ModelViewSet):
    serializer_class = AttendanceSerializer
    permission_classes = [IsAuthenticated, IsReadOnlyStudentParentTeacher]
    queryset = Attendance.objects.select_related("student", "subject")
    filterset_fields = ["student", "subject", "lesson_date", "status"]
    search_fields = ["status"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        profile = _profile(user)
        if user.is_superuser:
            return qs
        if not profile:
            return qs.none()
        if profile.role == UserProfile.Role.TEACHER:
            return qs.filter(subject_id__in=_teacher_subject_ids(user))
        if profile.role in {UserProfile.Role.STUDENT, UserProfile.Role.PARENT}:
            return _for_student_or_parent(qs, user)
        return qs

    def perform_create(self, serializer):
        user = self.request.user
        profile = _profile(user)
        subject = serializer.validated_data["subject"]
        student = serializer.validated_data["student"]
        if profile and profile.role == UserProfile.Role.TEACHER and subject.id not in _teacher_subject_ids(user):
            raise ApiPermissionDenied("Нельзя отмечать посещаемость по чужому предмету.")
        if not _is_student_user(student):
            raise ApiPermissionDenied("Посещаемость отмечается только для ученика.")
        serializer.save()
