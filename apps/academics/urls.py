from django.urls import path

from apps.academics.views import schedule_list_view

app_name = "academics"

urlpatterns = [
    path("schedule/", schedule_list_view, name="schedule-list"),
]
