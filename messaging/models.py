from django.conf import settings
from django.db import models
from django.db.models import Q


class Message(models.Model):
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_messages"
    )
    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_messages"
    )
    body = models.TextField(max_length=2000)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.sender} to {self.receiver}: {self.body[:30]}"


def conversation_between(a, b):
    return Message.objects.filter(
        Q(sender=a, receiver=b) | Q(sender=b, receiver=a)
    ).select_related("sender")
