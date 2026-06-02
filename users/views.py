from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render

from game_app.models import GameResult
from .forms import RegistrationForm, LoginForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.full_name = form.cleaned_data["full_name"]
            user.phone_number = form.cleaned_data["phone_number"]
            user.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.full_name or user.username}! Your account is ready.")
            return redirect("home")
    else:
        form = RegistrationForm()
    return render(request, "users/register.html", {"form": form})


class CustomLoginView(LoginView):
    template_name = "users/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("home")


@login_required
def profile_view(request):
    recent_games = GameResult.objects.filter(user=request.user).order_by("-completed_at")[:10]
    context = {
        "profile_user": request.user,
        "recent_games": recent_games,
    }
    return render(request, "users/profile.html", context)
