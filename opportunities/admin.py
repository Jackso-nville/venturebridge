from django.contrib import admin
from .models import Opportunity


@admin.register(Opportunity)
class OpportunityAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "kind", "sector", "is_open", "is_hidden", "deadline", "created_at")
    list_filter = ("kind", "sector", "is_open", "is_hidden")
    search_fields = ("title", "description")
    actions = ["hide", "unhide"]

    @admin.action(description="Hide selected opportunities")
    def hide(self, request, queryset):
        queryset.update(is_hidden=True)

    @admin.action(description="Unhide selected opportunities")
    def unhide(self, request, queryset):
        queryset.update(is_hidden=False)
