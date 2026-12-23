from django.conf import settings
from django.db import models


class Report(models.Model):
    OPEN = "open"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"
    STATUS_CHOICES = [
        (OPEN, "Open"),
        (RESOLVED, "Resolved (hidden)"),
        (DISMISSED, "Dismissed"),
    ]
    REASON_CHOICES = [
        ("spam", "Spam"),
        ("scam", "Scam or fraud"),
        ("inappropriate", "Inappropriate content"),
        ("misleading", "Misleading information"),
        ("other", "Other"),
    ]

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reports_made"
    )
    startup = models.ForeignKey(
        "startups.Startup", null=True, blank=True, on_delete=models.CASCADE, related_name="reports"
    )
    opportunity = models.ForeignKey(
        "opportunities.Opportunity", null=True, blank=True, on_delete=models.CASCADE,
        related_name="reports",
    )
    reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    details = models.TextField(max_length=500, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=OPEN)
    handled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_reason_display()} - {self.target}"

    @property
    def target(self):
        return self.startup or self.opportunity

    @property
    def target_type(self):
        return "Startup" if self.startup_id else "Opportunity"
