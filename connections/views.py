from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import User
from startups.models import Startup
from .forms import ConnectionRequestForm
from .models import ConnectionRequest, connection_state


@login_required
def send_request(request, username):
    receiver = get_object_or_404(User, username=username)

    if receiver == request.user:
        messages.error(request, "You can't send a request to yourself.")
        return redirect("profile", username=username)

    state = connection_state(request.user, receiver)
    if state != "none":
        messages.info(request, "You already have a request or connection with this person.")
        return redirect("profile", username=username)

    startup = None
    startup_id = request.GET.get("startup")
    if startup_id and startup_id.isdigit():
        startup = Startup.objects.filter(pk=startup_id, owner=receiver).first()

    if request.method == "POST":
        form = ConnectionRequestForm(request.POST)
        if form.is_valid():
            req = form.save(commit=False)
            req.sender = request.user
            req.receiver = receiver
            req.startup = startup
            req.save()
            messages.success(request, f"Request sent to {receiver.username}.")
            return redirect("profile", username=username)
    else:
        form = ConnectionRequestForm()

    return render(request, "connections/send_request.html", {
        "form": form,
        "receiver": receiver,
        "startup": startup,
    })


@login_required
def inbox(request):
    user = request.user
    received = ConnectionRequest.objects.filter(
        receiver=user, status=ConnectionRequest.PENDING
    ).select_related("sender", "startup")
    sent = ConnectionRequest.objects.filter(
        sender=user, status=ConnectionRequest.PENDING
    ).select_related("receiver", "startup")
    accepted = ConnectionRequest.objects.filter(
        Q(sender=user) | Q(receiver=user), status=ConnectionRequest.ACCEPTED
    ).select_related("sender", "receiver")

    return render(request, "connections/inbox.html", {
        "received": received,
        "sent": sent,
        "connections": [r.other_user(user) for r in accepted],
    })


@login_required
@require_POST
def respond(request, pk):
    req = get_object_or_404(
        ConnectionRequest, pk=pk, receiver=request.user, status=ConnectionRequest.PENDING
    )
    action = request.POST.get("action")

    if action == "accept":
        req.status = ConnectionRequest.ACCEPTED
        messages.success(request, f"You are now connected with {req.sender.username}.")
    elif action == "decline":
        req.status = ConnectionRequest.DECLINED
        messages.info(request, "Request declined.")
    else:
        messages.error(request, "Unknown action.")
        return redirect("inbox")

    req.responded_at = timezone.now()
    req.save()
    return redirect("inbox")
