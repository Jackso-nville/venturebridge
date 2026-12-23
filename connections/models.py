from django.conf import settings
from django.db import models
from django.db.models import Q


class ConnectionRequest(models.Model):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (ACCEPTED, "Accepted"),
        (DECLINED, "Declined"),
    ]

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_requests"
    )
    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_requests"
    )
    startup = models.ForeignKey(
        "startups.Startup", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="requests",
    )
    message = models.TextField(max_length=500)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.sender} to {self.receiver} ({self.status})"

    def other_user(self, user):
        return self.receiver if self.sender == user else self.sender


def connection_state(user, other):
    """Relationship between two users: none, pending_sent, pending_received, connected."""
    if not user.is_authenticated or user == other:
        return None
    req = ConnectionRequest.objects.filter(
        Q(sender=user, receiver=other) | Q(sender=other, receiver=user),
        status__in=[ConnectionRequest.PENDING, ConnectionRequest.ACCEPTED],
    ).first()
    if req is None:
        return "none"
    if req.status == ConnectionRequest.ACCEPTED:
        return "connected"
    return "pending_sent" if req.sender == user else "pending_received"
