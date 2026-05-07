from django.urls import path

from apps.users.views import dashboard_view, register_view

app_name = "users"

urlpatterns = [
    path("", dashboard_view, name="dashboard"),
    path("register/", register_view, name="register"),
]
