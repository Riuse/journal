from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.academics.views import ClassGroupViewSet, ScheduleViewSet, SubjectViewSet
from apps.diary.views import AttendanceViewSet, GradeViewSet, HomeworkViewSet

router = DefaultRouter()
router.register("schedule", ScheduleViewSet, basename="schedule")
router.register("grades", GradeViewSet, basename="grade")
router.register("homework", HomeworkViewSet, basename="homework")
router.register("attendance", AttendanceViewSet, basename="attendance")
router.register("subjects", SubjectViewSet, basename="subject")
router.register("groups", ClassGroupViewSet, basename="group")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include(("apps.users.urls", "users"), namespace="users")),
    path("", include(("apps.academics.urls", "academics"), namespace="academics")),
    path("", include(("apps.diary.urls", "diary"), namespace="diary")),
    path("api/", include(router.urls)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
