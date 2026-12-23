from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone

from startups.models import Startup


class Opportunity(models.Model):
    KIND_CHOICES = [
        ("funding", "Funding"),
        ("partnership", "Partnership"),
        ("collaboration", "Collaboration"),
        ("mentorship", "Mentorship"),
        ("service", "Service / Supplier"),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="opportunities"
    )
    startup = models.ForeignKey(
        Startup, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="opportunities",
    )
    title = models.CharField(max_length=140)
    kind = models.CharField(max_length=20, choices=KIND_CHOICES)
    sector = models.CharField(max_length=20, choices=Startup.SECTOR_CHOICES)
    description = models.TextField()
    location = models.CharField(max_length=100, blank=True)
    amount = models.CharField(
        max_length=60, blank=True, help_text="Optional, e.g. KES 500,000 or USD 10k-50k"
    )
    deadline = models.DateField(null=True, blank=True)
    is_open = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_hidden = models.BooleanField(default=False, help_text="Hidden from the public by moderators")

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "opportunities"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("opportunity_detail", args=[self.pk])

    @property
    def is_expired(self):
        return bool(self.deadline and self.deadline < timezone.localdate())

    @property
    def is_active(self):
        return self.is_open and not self.is_expired
