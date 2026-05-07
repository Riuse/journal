from django.contrib import admin

from apps.academics.models import ClassGroup, Schedule, Subject


@admin.register(ClassGroup)
class ClassGroupAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "study_year", "curator")
    search_fields = ("name",)
    list_filter = ("study_year",)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "teacher")
    search_fields = ("name",)


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ("id", "weekday", "start_time", "subject", "class_group", "classroom")
    list_filter = ("weekday", "class_group")
    search_fields = ("subject__name", "classroom")
