from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import User
from connections.models import connection_state
from .forms import MessageForm
from .models import Message, conversation_between


def _serialize(m, user):
    return {
        "id": m.id,
        "body": m.body,
        "mine": m.sender_id == user.id,
        "time": timezone.localtime(m.created_at).strftime("%b %d, %H:%M"),
    }


def _get_connected_user(request, username):
    """Return the other user, or raise 403 unless the two are connected."""
    other = get_object_or_404(User, username=username)
    if other == request.user or connection_state(request.user, other) != "connected":
        raise PermissionDenied
    return other


@login_required
def conversations(request):
    user = request.user
    msgs = (
        Message.objects.filter(Q(sender=user) | Q(receiver=user))
        .select_related("sender", "receiver")
        .order_by("-created_at")
    )
    seen = {}
    for m in msgs:
        other = m.receiver if m.sender == user else m.sender
        if other.pk not in seen:
            seen[other.pk] = {"user": other, "last": m, "unread": 0}
        if m.receiver == user and not m.is_read:
            seen[other.pk]["unread"] += 1
    return render(request, "messaging/conversations.html", {"items": list(seen.values())})


@login_required
def thread(request, username):
    other = _get_connected_user(request, username)
    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"

    if request.method == "POST":
        form = MessageForm(request.POST)
        if form.is_valid():
            m = form.save(commit=False)
            m.sender = request.user
            m.receiver = other
            m.save()
            if is_ajax:
                return JsonResponse({"message": _serialize(m, request.user)})
            return redirect("thread", username=username)
        if is_ajax:
            return JsonResponse({"error": "Message can't be empty."}, status=400)
    else:
        form = MessageForm()

    Message.objects.filter(sender=other, receiver=request.user, is_read=False).update(is_read=True)
    chat = list(conversation_between(request.user, other))
    return render(request, "messaging/thread.html", {
        "other": other,
        "chat": chat,
        "last_id": chat[-1].id if chat else 0,
        "form": form,
    })


@login_required
def poll(request, username):
    other = _get_connected_user(request, username)
    after = request.GET.get("after", "0")
    after = int(after) if after.isdigit() else 0

    new = list(Message.objects.filter(sender=other, receiver=request.user, id__gt=after))
    Message.objects.filter(pk__in=[m.pk for m in new]).update(is_read=True)
    return JsonResponse({"messages": [_serialize(m, request.user) for m in new]})
