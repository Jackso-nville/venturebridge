from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render

from connections.models import connection_state
from .forms import ProfileForm, SignUpForm
from .models import Profile, User


def signup(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
            except IntegrityError:
                form.add_error("email", "An account with this email or username already exists.")
            else:
                login(request, user)
                messages.success(request, "Welcome to VentureBridge! Complete your profile to get started.")
                return redirect("profile_edit")
    else:
        form = SignUpForm()

    return render(request, "accounts/signup.html", {"form": form})


def profile_detail(request, username):
    profile_user = get_object_or_404(User, username=username)
    profile, _ = Profile.objects.get_or_create(user=profile_user)

    startups = profile_user.startups.all()
    opportunities = profile_user.opportunities.all()
    if not (request.user == profile_user or request.user.is_staff):
        startups = startups.filter(is_hidden=False)
        opportunities = opportunities.filter(is_hidden=False)

    return render(request, "accounts/profile.html", {
        "profile_user": profile_user,
        "profile": profile,
        "connection_state": connection_state(request.user, profile_user),
        "profile_startups": startups,
        "profile_opportunities": opportunities,
    })


@login_required
def profile_edit(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect("profile", username=request.user.username)
    else:
        form = ProfileForm(instance=profile)

    return render(request, "accounts/profile_edit.html", {"form": form})
