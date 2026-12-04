from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Avg
from django.shortcuts import redirect, render

from .forms import ProfileForm, SignupForm
from .models import Profile


def signup(request):
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to Travel Partner Finder.")
            return redirect("trips:dashboard")
        messages.error(request, "Please fix the highlighted signup fields.")
    else:
        form = SignupForm()
    return render(request, "accounts/signup.html", {"form": form})


@login_required
def profile(request):
    profile_obj, _ = Profile.objects.get_or_create(
        user=request.user,
        defaults={"name": request.user.get_full_name() or request.user.username},
    )

    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect("accounts:profile")
        messages.error(request, "Please review your profile details.")
    else:
        form = ProfileForm(instance=profile_obj)

    return render(
        request,
        "accounts/profile.html",
        {
            "form": form,
            "profile": profile_obj,
            "rating": {
                "average": round(
                    float(
                        request.user.received_reviews.aggregate(value=Avg("rating"))["value"]
                        or 0
                    ),
                    1,
                ),
                "count": request.user.received_reviews.count(),
            },
        },
    )
