from django.conf import settings
from django.db import models
from django.urls import reverse


class Startup(models.Model):
    SECTOR_CHOICES = [
        ("agriculture", "Agriculture"),
        ("fintech", "Fintech"),
        ("health", "Health"),
        ("education", "Education"),
        ("ecommerce", "E-commerce"),
        ("technology", "Technology"),
        ("energy", "Energy"),
        ("creative", "Creative"),
        ("other", "Other"),
    ]
    STAGE_CHOICES = [
        ("idea", "Idea"),
        ("prototype", "Prototype"),
        ("launched", "Launched"),
        ("growing", "Growing"),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="startups"
    )
    name = models.CharField(max_length=100)
    tagline = models.CharField(max_length=140)
    description = models.TextField()
    sector = models.CharField(max_length=20, choices=SECTOR_CHOICES)
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES)
    location = models.CharField(max_length=100, blank=True)
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to="logos/", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_hidden = models.BooleanField(default=False, help_text="Hidden from the public by moderators")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("startup_detail", args=[self.pk])
