from django.urls import path

from apps.diary.views import (
    attendance_create_view,
    attendance_list_view,
    grade_create_view,
    grade_list_view,
    grade_update_view,
    homework_create_view,
    homework_list_view,
)

app_name = "diary"

urlpatterns = [
    path("grades/", grade_list_view, name="grade-list"),
    path("grades/create/", grade_create_view, name="grade-create"),
    path("grades/<int:pk>/edit/", grade_update_view, name="grade-update"),
    path("homework/", homework_list_view, name="homework-list"),
    path("homework/create/", homework_create_view, name="homework-create"),
    path("attendance/", attendance_list_view, name="attendance-list"),
    path("attendance/create/", attendance_create_view, name="attendance-create"),
]
