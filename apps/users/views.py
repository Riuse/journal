from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from apps.users.forms import CustomUserCreationForm
from apps.users.models import UserProfile


def register_view(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user, role=UserProfile.Role.STUDENT)
            login(request, user)
            return redirect("users:dashboard")
    else:
        form = CustomUserCreationForm()
    return render(request, "registration/register.html", {"form": form})


@login_required
def dashboard_view(request):
    role = getattr(request.user.profile, "role", None) if hasattr(request.user, "profile") else None
    return render(request, "users/dashboard.html", {"role": role})
