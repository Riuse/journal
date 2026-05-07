from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from apps.academics.models import ClassGroup, Schedule, Subject
from apps.academics.serializers import ClassGroupSerializer, ScheduleSerializer, SubjectSerializer
from apps.users.models import UserProfile
from apps.users.permissions import IsTeacherOrAdmin


def _filter_for_role(queryset, user, owner_field: str = "student"):
    if user.is_superuser or not hasattr(user, "profile"):
        return queryset
    profile = user.profile
    if profile.role == UserProfile.Role.STUDENT:
        return queryset.filter(**{owner_field: user})
    if profile.role == UserProfile.Role.PARENT and profile.student_id:
        return queryset.filter(**{owner_field + "_id": profile.student_id})
    return queryset


def _teacher_subject_ids(user):
    ids = set(user.subjects.values_list("id", flat=True))
    if hasattr(user, "profile"):
        ids.update(user.profile.subjects.values_list("id", flat=True))
    return ids


@login_required
def schedule_list_view(request):
    queryset = Schedule.objects.select_related("subject", "class_group")
    if hasattr(request.user, "profile"):
        profile = request.user.profile
        if profile.role == UserProfile.Role.TEACHER:
            queryset = queryset.filter(subject_id__in=_teacher_subject_ids(request.user))
        elif profile.role == UserProfile.Role.STUDENT and profile.class_group_id:
            queryset = queryset.filter(class_group_id=profile.class_group_id)
        elif profile.role == UserProfile.Role.PARENT and profile.student_id:
            student_profile = getattr(profile.student, "profile", None)
            if student_profile and student_profile.class_group_id:
                queryset = queryset.filter(class_group_id=student_profile.class_group_id)
            else:
                queryset = queryset.none()
    return render(request, "academics/schedule_list.html", {"schedules": queryset})


class SubjectViewSet(ModelViewSet):
    serializer_class = SubjectSerializer
    permission_classes = [IsAuthenticated, IsTeacherOrAdmin]
    queryset = Subject.objects.select_related("teacher")
    search_fields = ["name"]

    def get_queryset(self):
        qs = super().get_queryset()
        if not hasattr(self.request.user, "profile"):
            return qs.none()
        profile = self.request.user.profile
        if profile.role == UserProfile.Role.TEACHER:
            return qs.filter(id__in=_teacher_subject_ids(self.request.user))
        if profile.role in {UserProfile.Role.STUDENT, UserProfile.Role.PARENT}:
            return qs
        return qs


class ClassGroupViewSet(ModelViewSet):
    serializer_class = ClassGroupSerializer
    permission_classes = [IsAuthenticated, IsTeacherOrAdmin]
    queryset = ClassGroup.objects.select_related("curator")
    search_fields = ["name"]


class ScheduleViewSet(ModelViewSet):
    serializer_class = ScheduleSerializer
    permission_classes = [IsAuthenticated]
    queryset = Schedule.objects.select_related("subject", "class_group")
    filterset_fields = ["class_group", "weekday", "subject"]
    search_fields = ["classroom"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_superuser:
            return qs
        if not hasattr(user, "profile"):
            return qs.none()
        profile = user.profile
        if profile.role == UserProfile.Role.TEACHER:
            return qs.filter(subject_id__in=_teacher_subject_ids(user))
        if profile.role == UserProfile.Role.STUDENT and profile.class_group_id:
            return qs.filter(class_group_id=profile.class_group_id)
        if profile.role == UserProfile.Role.PARENT and profile.student_id:
            student_profile = getattr(profile.student, "profile", None)
            if student_profile and student_profile.class_group_id:
                return qs.filter(class_group_id=student_profile.class_group_id)
        return qs
