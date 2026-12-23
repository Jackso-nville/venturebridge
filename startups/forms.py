from django import forms
from .models import Startup


class StartupForm(forms.ModelForm):
    class Meta:
        model = Startup
        fields = (
            "name", "tagline", "description", "sector",
            "stage", "location", "website", "logo",
        )
        widgets = {"description": forms.Textarea(attrs={"rows": 6})}
