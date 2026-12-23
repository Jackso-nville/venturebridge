from django.contrib import admin
from .models import Startup


@admin.register(Startup)
class StartupAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "sector", "stage", "is_hidden", "created_at")
    list_filter = ("sector", "stage", "is_hidden")
    search_fields = ("name", "tagline")
    actions = ["hide", "unhide"]

    @admin.action(description="Hide selected startups")
    def hide(self, request, queryset):
        queryset.update(is_hidden=True)

    @admin.action(description="Unhide selected startups")
    def unhide(self, request, queryset):
        queryset.update(is_hidden=False)
