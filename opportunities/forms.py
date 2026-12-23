from django import forms
from startups.models import Startup
from .models import Opportunity


class OpportunityForm(forms.ModelForm):
    class Meta:
        model = Opportunity
        fields = (
            "title", "kind", "sector", "startup", "description",
            "location", "amount", "deadline", "is_open",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 6}),
            "deadline": forms.DateInput(attrs={"type": "date"}),
        }
        labels = {"startup": "Related startup (optional)", "is_open": "Open for responses"}

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Only offer the poster's own startups
        qs = Startup.objects.filter(owner=user) if user else Startup.objects.none()
        self.fields["startup"].queryset = qs
        self.fields["startup"].required = False
