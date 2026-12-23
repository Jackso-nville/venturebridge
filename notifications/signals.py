from django.db.models.signals import post_save
from django.dispatch import receiver
from django.urls import reverse

from connections.models import ConnectionRequest
from messaging.models import Message
from .models import Notification, notify


@receiver(post_save, sender=ConnectionRequest)
def on_connection_request(sender, instance, created, **kwargs):
    if created:
        notify(
            instance.receiver, instance.sender, "request",
            f"{instance.sender.username} sent you a collaboration request.",
            reverse("inbox"),
        )
    elif instance.status == ConnectionRequest.ACCEPTED:
        notify(
            instance.sender, instance.receiver, "accepted",
            f"{instance.receiver.username} accepted your request.",
            reverse("profile", args=[instance.receiver.username]),
        )


@receiver(post_save, sender=Message)
def on_message(sender, instance, created, **kwargs):
    if not created:
        return
    # One unread notification per sender, so a busy chat doesn't flood the bell
    already = Notification.objects.filter(
        recipient=instance.receiver, actor=instance.sender, kind="message", is_read=False
    ).exists()
    if not already:
        notify(
            instance.receiver, instance.sender, "message",
            f"{instance.sender.username} sent you a message.",
            reverse("thread", args=[instance.sender.username]),
        )
