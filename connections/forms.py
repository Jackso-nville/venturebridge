from django import forms
from .models import ConnectionRequest


class ConnectionRequestForm(forms.ModelForm):
    class Meta:
        model = ConnectionRequest
        fields = ("message",)
        widgets = {
            "message": forms.Textarea(attrs={
                "rows": 5,
                "placeholder": "Introduce yourself and say why you'd like to connect...",
            })
        }
