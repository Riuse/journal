from django.contrib import admin

from apps.diary.models import Attendance, Grade, Homework


@admin.register(Homework)
class HomeworkAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "due_date", "subject", "class_group")
    list_filter = ("due_date", "class_group", "subject")
    search_fields = ("title", "description")


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ("id", "student", "subject", "teacher", "value", "date")
    list_filter = ("subject", "date")
    search_fields = ("student__username", "comment")
    readonly_fields = ("date",)


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("id", "student", "subject", "lesson_date", "status")
    list_filter = ("status", "lesson_date", "subject")
    search_fields = ("student__username",)
