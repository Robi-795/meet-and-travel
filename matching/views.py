from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Avg, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import Profile
from trips.models import TravelPlan

from .models import JoinRequest, Review


def _is_ajax(request):
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


def _date_ranges_overlap(first_plan, second_plan):
    return first_plan.start_date <= second_plan.end_date and second_plan.start_date <= first_plan.end_date


def _budget_is_similar(first_budget, second_budget):
    highest = max(Decimal(first_budget), Decimal(second_budget), Decimal("1"))
    difference = abs(Decimal(first_budget) - Decimal(second_budget))
    return difference <= highest * Decimal("0.20")


def _profile_for(user):
    profile, _ = Profile.objects.get_or_create(
        user=user,
        defaults={"name": user.get_full_name() or user.username},
    )
    return profile


def calculate_match_score(user, candidate_plan):
    user_plans = list(TravelPlan.objects.filter(user=user))
    user_profile = _profile_for(user)
    candidate_profile = _profile_for(candidate_plan.user)
    user_interests = set(user_profile.interests or [])
    candidate_interests = set(candidate_profile.interests or [])
    interests_score = 20 if user_interests.intersection(candidate_interests) else 0

    if not user_plans:
        return interests_score

    best_score = 0
    for user_plan in user_plans:
        score = interests_score
        if user_plan.destination.strip().lower() == candidate_plan.destination.strip().lower():
            score += 40
        if _date_ranges_overlap(user_plan, candidate_plan):
            score += 30
        if _budget_is_similar(user_plan.budget, candidate_plan.budget):
            score += 10
        best_score = max(best_score, score)
    return best_score


def _user_rating(user):
    average = user.received_reviews.aggregate(value=Avg("rating"))["value"]
    return {
        "average": round(float(average), 1) if average else 0,
        "count": user.received_reviews.count(),
    }


def _join_request_for(user, plan):
    if not user.is_authenticated or plan.user_id == user.id:
        return None
    return JoinRequest.objects.filter(travel_plan=plan, requester=user).first()


def _match_payload(user, plan):
    join_request = _join_request_for(user, plan)
    rating = _user_rating(plan.user)
    return {
        "id": plan.id,
        "destination": plan.destination,
        "owner": plan.user.profile.name if hasattr(plan.user, "profile") else plan.user.username,
        "owner_username": plan.user.username,
        "budget": f"{plan.budget:.2f}",
        "start_date": plan.start_date.isoformat(),
        "end_date": plan.end_date.isoformat(),
        "start_date_display": plan.start_date.strftime("%b %d, %Y"),
        "end_date_display": plan.end_date.strftime("%b %d, %Y"),
        "trip_type": plan.get_trip_type_display(),
        "description": plan.description,
        "score": calculate_match_score(user, plan),
        "rating_average": rating["average"],
        "rating_count": rating["count"],
        "request_status": join_request.status if join_request else "",
        "send_url": reverse("matching:send_request", kwargs={"plan_id": plan.pk}),
        "chat_url": reverse("messaging:chat", kwargs={"request_id": join_request.pk})
        if join_request and join_request.status == "accepted"
        else "",
    }


def _request_payload(join_request):
    other_user = (
        join_request.requester
        if join_request.travel_plan.user_id != join_request.requester_id
        else join_request.travel_plan.user
    )
    return {
        "id": join_request.id,
        "destination": join_request.travel_plan.destination,
        "requester": join_request.requester.profile.name
        if hasattr(join_request.requester, "profile")
        else join_request.requester.username,
        "owner": join_request.travel_plan.user.profile.name
        if hasattr(join_request.travel_plan.user, "profile")
        else join_request.travel_plan.user.username,
        "status": join_request.status,
        "status_display": join_request.get_status_display(),
        "note": join_request.note,
        "can_review": join_request.status == "accepted"
        and join_request.travel_plan.end_date <= timezone.localdate(),
        "chat_url": reverse("messaging:chat", kwargs={"request_id": join_request.pk})
        if join_request.status == "accepted"
        else "",
        "other_user_id": other_user.id,
    }


def _notification_payload(user):
    from messaging.models import Message

    incoming = JoinRequest.objects.filter(
        travel_plan__user=user,
        status="pending",
    ).select_related("requester", "travel_plan")[:6]
    request_updates = JoinRequest.objects.filter(
        requester=user,
        status__in=["accepted", "rejected"],
    ).select_related("travel_plan", "travel_plan__user")[:6]
    unread_messages = Message.objects.filter(
        recipient=user,
        is_read=False,
    ).select_related("sender", "join_request", "join_request__travel_plan")[:6]

    unread_request_count = JoinRequest.objects.filter(
        Q(travel_plan__user=user, owner_seen=False)
        | Q(requester=user, requester_seen=False, status__in=["accepted", "rejected"])
    ).count()
    unread_message_count = Message.objects.filter(recipient=user, is_read=False).count()

    items = []
    for join_request in incoming:
        items.append(
            {
                "type": "request",
                "text": f"{join_request.requester.profile.name if hasattr(join_request.requester, 'profile') else join_request.requester.username} wants to join {join_request.travel_plan.destination}.",
                "url": reverse("matching:requests"),
            }
        )
    for join_request in request_updates:
        items.append(
            {
                "type": join_request.status,
                "text": f"Your request for {join_request.travel_plan.destination} was {join_request.status}.",
                "url": reverse("matching:requests"),
            }
        )
    for message in unread_messages:
        items.append(
            {
                "type": "message",
                "text": f"New message from {message.sender.profile.name if hasattr(message.sender, 'profile') else message.sender.username}.",
                "url": reverse("messaging:chat", kwargs={"request_id": message.join_request_id}),
            }
        )

    return {
        "count": unread_request_count + unread_message_count,
        "request_count": unread_request_count,
        "message_count": unread_message_count,
        "items": items[:10],
    }


@login_required
def matching_list(request):
    plans = (
        TravelPlan.objects.exclude(user=request.user)
        .select_related("user", "user__profile")
        .prefetch_related("join_requests", "user__received_reviews")
    )
    match_cards = sorted(
        [_match_payload(request.user, plan) for plan in plans],
        key=lambda item: item["score"],
        reverse=True,
    )
    return render(
        request,
        "matching/match_list.html",
        {
            "matches": match_cards,
        },
    )


@login_required
def join_requests(request):
    incoming = (
        JoinRequest.objects.filter(travel_plan__user=request.user)
        .select_related("requester", "requester__profile", "travel_plan")
        .order_by("-created_at")
    )
    sent = (
        JoinRequest.objects.filter(requester=request.user)
        .select_related("travel_plan", "travel_plan__user", "travel_plan__user__profile")
        .order_by("-created_at")
    )
    return render(
        request,
        "matching/join_requests.html",
        {
            "incoming_requests": incoming,
            "sent_requests": sent,
            "today": timezone.localdate(),
        },
    )


@login_required
@require_POST
def send_join_request(request, plan_id):
    plan = get_object_or_404(TravelPlan, pk=plan_id)
    if plan.user_id == request.user.id:
        return JsonResponse(
            {"success": False, "message": "You already own this trip."},
            status=400,
        )

    join_request, created = JoinRequest.objects.get_or_create(
        travel_plan=plan,
        requester=request.user,
        defaults={
            "note": request.POST.get("note", "").strip(),
            "owner_seen": False,
            "requester_seen": True,
        },
    )

    if not created:
        return JsonResponse(
            {
                "success": True,
                "message": f"Request already {join_request.status}.",
                "request": _request_payload(join_request),
                "match": _match_payload(request.user, plan),
            }
        )

    return JsonResponse(
        {
            "success": True,
            "message": "Join request sent.",
            "request": _request_payload(join_request),
            "match": _match_payload(request.user, plan),
        },
        status=201,
    )


@login_required
@require_POST
def respond_join_request(request, request_id):
    join_request = get_object_or_404(
        JoinRequest,
        pk=request_id,
        travel_plan__user=request.user,
    )
    action = request.POST.get("action")
    if action not in {"accepted", "rejected"}:
        return JsonResponse(
            {"success": False, "message": "Choose accept or reject."},
            status=400,
        )

    join_request.status = action
    join_request.owner_seen = True
    join_request.requester_seen = False
    join_request.save(update_fields=["status", "owner_seen", "requester_seen", "updated_at"])

    return JsonResponse(
        {
            "success": True,
            "message": f"Request {join_request.status}.",
            "request": _request_payload(join_request),
            "notifications": _notification_payload(request.user),
        }
    )


@login_required
@require_POST
def submit_review(request, request_id):
    join_request = get_object_or_404(JoinRequest, pk=request_id, status="accepted")
    if request.user.id not in {join_request.requester_id, join_request.travel_plan.user_id}:
        return JsonResponse(
            {"success": False, "message": "You cannot review this traveler."},
            status=403,
        )
    if join_request.travel_plan.end_date > timezone.localdate():
        return JsonResponse(
            {"success": False, "message": "Reviews open after the trip ends."},
            status=400,
        )

    reviewed_user = (
        join_request.travel_plan.user
        if request.user.id == join_request.requester_id
        else join_request.requester
    )
    try:
        rating = int(request.POST.get("rating", 0))
    except (TypeError, ValueError):
        rating = 0

    if rating < 1 or rating > 5:
        return JsonResponse(
            {"success": False, "message": "Choose a rating from 1 to 5."},
            status=400,
        )

    review, created = Review.objects.update_or_create(
        reviewer=request.user,
        reviewed_user=reviewed_user,
        travel_plan=join_request.travel_plan,
        defaults={
            "rating": rating,
            "comment": request.POST.get("comment", "").strip(),
        },
    )
    return JsonResponse(
        {
            "success": True,
            "message": "Review saved." if created else "Review updated.",
            "rating": review.rating,
            "average": _user_rating(reviewed_user)["average"],
        }
    )


@login_required
def notifications(request):
    return JsonResponse(_notification_payload(request.user))


@login_required
@require_POST
def mark_notifications_read(request):
    JoinRequest.objects.filter(travel_plan__user=request.user, owner_seen=False).update(
        owner_seen=True
    )
    JoinRequest.objects.filter(
        requester=request.user,
        requester_seen=False,
        status__in=["accepted", "rejected"],
    ).update(requester_seen=True)

    from messaging.models import Message

    Message.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    return JsonResponse({"success": True, "notifications": _notification_payload(request.user)})
