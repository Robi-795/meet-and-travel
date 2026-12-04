from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from .forms import TravelPlanForm
from .models import TravelPlan


def _user_plans(user):
    return TravelPlan.objects.filter(user=user)


def _stats(user):
    today = timezone.localdate()
    plans = _user_plans(user)
    return {
        "total": plans.count(),
        "upcoming": plans.filter(start_date__gte=today).count(),
    }


def _plan_payload(plan):
    return {
        "id": plan.id,
        "destination": plan.destination,
        "budget": f"{plan.budget:.2f}",
        "start_date": plan.start_date.isoformat(),
        "end_date": plan.end_date.isoformat(),
        "start_date_display": plan.start_date.strftime("%b %d, %Y"),
        "end_date_display": plan.end_date.strftime("%b %d, %Y"),
        "trip_type": plan.trip_type,
        "trip_type_display": plan.get_trip_type_display(),
        "description": plan.description,
        "edit_url": reverse("trips:update", kwargs={"pk": plan.pk}),
        "delete_url": reverse("trips:delete", kwargs={"pk": plan.pk}),
    }


def _is_ajax(request):
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


@login_required
def dashboard(request):
    today = timezone.localdate()
    plans = _user_plans(request.user)
    upcoming_plans = plans.filter(end_date__gte=today)[:6]
    return render(
        request,
        "dashboard.html",
        {
            "plans": upcoming_plans,
            "plan_form": TravelPlanForm(),
            "stats": _stats(request.user),
        },
    )


@login_required
def plan_list(request):
    plans = _user_plans(request.user)
    return render(
        request,
        "trips/plan_list.html",
        {
            "plans": plans,
            "plan_form": TravelPlanForm(),
            "stats": _stats(request.user),
        },
    )


@login_required
def plan_create(request):
    if request.method == "POST":
        form = TravelPlanForm(request.POST)
        if form.is_valid():
            plan = form.save(commit=False)
            plan.user = request.user
            plan.save()
            if _is_ajax(request):
                return JsonResponse(
                    {
                        "success": True,
                        "message": "Travel plan created.",
                        "plan": _plan_payload(plan),
                        "stats": _stats(request.user),
                    },
                    status=201,
                )
            messages.success(request, "Travel plan created.")
            return redirect("trips:plan_list")
        if _is_ajax(request):
            return JsonResponse(
                {
                    "success": False,
                    "message": "Please fix the highlighted trip fields.",
                    "errors": form.errors.get_json_data(),
                },
                status=400,
            )
        messages.error(request, "Please fix the highlighted trip fields.")
    else:
        form = TravelPlanForm()

    return render(
        request,
        "trips/plan_form.html",
        {
            "form": form,
            "form_title": "Create Travel Plan",
            "submit_label": "Create plan",
        },
    )


@login_required
def plan_update(request, pk):
    plan = get_object_or_404(TravelPlan, pk=pk, user=request.user)
    if request.method == "POST":
        form = TravelPlanForm(request.POST, instance=plan)
        if form.is_valid():
            plan = form.save()
            if _is_ajax(request):
                return JsonResponse(
                    {
                        "success": True,
                        "message": "Travel plan updated.",
                        "plan": _plan_payload(plan),
                        "stats": _stats(request.user),
                    }
                )
            messages.success(request, "Travel plan updated.")
            return redirect("trips:plan_list")
        if _is_ajax(request):
            return JsonResponse(
                {
                    "success": False,
                    "message": "Please fix the highlighted trip fields.",
                    "errors": form.errors.get_json_data(),
                },
                status=400,
            )
        messages.error(request, "Please fix the highlighted trip fields.")
    else:
        form = TravelPlanForm(instance=plan)

    return render(
        request,
        "trips/plan_form.html",
        {
            "form": form,
            "form_title": "Edit Travel Plan",
            "submit_label": "Save changes",
            "plan": plan,
        },
    )


@login_required
def plan_delete(request, pk):
    plan = get_object_or_404(TravelPlan, pk=pk, user=request.user)
    if request.method == "POST":
        plan.delete()
        if _is_ajax(request):
            return JsonResponse(
                {
                    "success": True,
                    "message": "Travel plan deleted.",
                    "stats": _stats(request.user),
                }
            )
        messages.success(request, "Travel plan deleted.")
        return redirect("trips:plan_list")
    return render(request, "trips/confirm_delete.html", {"plan": plan})
