# main/forms.py
from django import forms
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

from .models import CallbackRequest


class CallbackRequestForm(forms.ModelForm):
    """
    Request-a-callback form used on the Home page.

    Improvements:
      - Stricter phone validation (digits, +, -, spaces, parentheses; min 7 chars)
      - Normalizes email to lowercase (matches model behavior elsewhere)
      - Honeypot field ('website') to filter simple bots
      - Friendly placeholders and aria-labels to match your template
      - Optional email is validated only when provided
    """

    # Honeypot: real users won't see/fill this (keep hidden in the template)
    website = forms.CharField(required=False, widget=forms.HiddenInput)

    # Slightly stricter than the template's pattern and friendly to copy/paste numbers
    phone = forms.RegexField(
        regex=r"^[0-9+\-\s()]{7,}$",
        error_messages={"invalid": "Please enter a valid phone number (digits, +, -, spaces, parentheses)."},
        widget=forms.TextInput(
            attrs={
                "placeholder": "+91 9XXXXXXXXX",
                "inputmode": "tel",
                "autocomplete": "tel",
                "aria-label": "Phone or WhatsApp number",
            }
        ),
    )

    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(
            attrs={
                "placeholder": "you@example.com",
                "inputmode": "email",
                "autocomplete": "email",
                "aria-label": "Email (optional)",
            }
        ),
    )

    name = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "placeholder": "Your name",
                "autocomplete": "name",
                "aria-label": "Full name",
            }
        )
    )

    preferred_time = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Anytime, Morning (9–12), Afternoon (12–4), Evening (4–8)",
                "aria-label": "Preferred time to call",
            }
        ),
    )

    interest = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={
                "placeholder": "e.g., Bharatanatyam, Carnatic vocals, Mridangam",
                "aria-label": "What are you interested in?",
            }
        ),
    )

    message = forms.CharField(
        required=False,
        widget=forms.Textarea(
            attrs={
                "placeholder": "Age group, experience level, preferred days, etc.",
                "rows": 4,
                "aria-label": "Additional details",
            }
        ),
    )

    class Meta:
        model = CallbackRequest
        fields = ["name", "phone", "email", "preferred_time", "interest", "message", "website"]

    # Extra guards (the widget already enforces a regex, but keep a clean_ hook)
    def clean_phone(self):
        phone = (self.cleaned_data.get("phone") or "").strip()
        if len(phone) < 7:
            raise forms.ValidationError("Please enter a valid phone number.")
        return phone

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip()
        if not email:
            return email
        try:
            validate_email(email)
        except ValidationError:
            raise forms.ValidationError("That email address looks invalid.")
        # normalize for dedupe consistency across the app
        return email.lower()

    def clean(self):
        cleaned = super().clean()
        # Honeypot: if filled, treat as spam
        if cleaned.get("website"):
            raise forms.ValidationError("Submission blocked.")
        return cleaned
