from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from matching.models import JoinRequest

from .models import Message


def _participant_filter(user):
    return Q(requester=user) | Q(travel_plan__user=user)


def _chat_request_or_404(user, request_id):
    return get_object_or_404(
        JoinRequest.objects.select_related(
            "requester",
            "requester__profile",
            "travel_plan",
            "travel_plan__user",
            "travel_plan__user__profile",
        ),
        _participant_filter(user),
        pk=request_id,
        status="accepted",
    )


def _other_user(join_request, user):
    return (
        join_request.travel_plan.user
        if user.id == join_request.requester_id
        else join_request.requester
    )


def _display_name(user):
    return user.profile.name if hasattr(user, "profile") else user.username


def _message_payload(message, current_user):
    return {
        "id": message.id,
        "body": message.body,
        "sender": _display_name(message.sender),
        "is_mine": message.sender_id == current_user.id,
        "created_at": message.created_at.strftime("%b %d, %I:%M %p"),
    }


def _thread_payload(join_request, user):
    other = _other_user(join_request, user)
    unread_count = Message.objects.filter(
        join_request=join_request,
        recipient=user,
        is_read=False,
    ).count()
    latest = join_request.messages.order_by("-created_at").first()
    return {
        "id": join_request.id,
        "destination": join_request.travel_plan.destination,
        "other_name": _display_name(other),
        "chat_url": reverse("messaging:chat", kwargs={"request_id": join_request.id}),
        "unread_count": unread_count,
        "latest_message": latest.body if latest else "No messages yet.",
    }


@login_required
def inbox(request):
    threads = (
        JoinRequest.objects.filter(_participant_filter(request.user), status="accepted")
        .select_related("requester", "requester__profile", "travel_plan", "travel_plan__user", "travel_plan__user__profile")
        .annotate(total_messages=Count("messages"))
        .order_by("-updated_at")
    )
    return render(
        request,
        "messaging/inbox.html",
        {"threads": [_thread_payload(thread, request.user) for thread in threads]},
    )


@login_required
def chat_room(request, request_id):
    join_request = _chat_request_or_404(request.user, request_id)
    other = _other_user(join_request, request.user)
    Message.objects.filter(
        join_request=join_request,
        recipient=request.user,
        is_read=False,
    ).update(is_read=True)

    return render(
        request,
        "messaging/chat.html",
        {
            "join_request": join_request,
            "other_user": other,
            "other_name": _display_name(other),
            "messages": [
                _message_payload(message, request.user)
                for message in join_request.messages.select_related("sender")
            ],
        },
    )


@login_required
def message_feed(request, request_id):
    join_request = _chat_request_or_404(request.user, request_id)
    after_id = request.GET.get("after")
    messages = join_request.messages.select_related("sender")
    if after_id and after_id.isdigit():
        messages = messages.filter(id__gt=int(after_id))

    Message.objects.filter(
        join_request=join_request,
        recipient=request.user,
        is_read=False,
    ).update(is_read=True)

    return JsonResponse(
        {
            "success": True,
            "messages": [_message_payload(message, request.user) for message in messages],
        }
    )


@login_required
@require_POST
def send_message(request, request_id):
    join_request = _chat_request_or_404(request.user, request_id)
    body = request.POST.get("body", "").strip()
    if not body:
        return JsonResponse(
            {"success": False, "message": "Message cannot be empty."},
            status=400,
        )

    recipient = _other_user(join_request, request.user)
    message = Message.objects.create(
        join_request=join_request,
        sender=request.user,
        recipient=recipient,
        body=body,
    )
    return JsonResponse(
        {
            "success": True,
            "message": _message_payload(message, request.user),
        },
        status=201,
    )
