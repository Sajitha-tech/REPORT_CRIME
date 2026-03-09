from django import forms
from .models import Complaint
from django.core.exceptions import ValidationError
import os

class ComplaintForm(forms.ModelForm):

    class Meta:
        model = Complaint
        fields = ["title", "description", "location", "category", "proof"]

        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-input",
                "placeholder": "Enter Case Title"
            }),
            "description": forms.Textarea(attrs={
                "class": "form-input",
                "placeholder": "Describe the incident in detail",
                "rows": 4
            }),
            "location": forms.TextInput(attrs={
                "class": "form-input",
                "placeholder": "Enter Incident Location"
            }),
            "category": forms.Select(attrs={
                "class": "form-input"
            }),
            "proof": forms.ClearableFileInput(attrs={
                "class": "file-input"
            })
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # 🔥 Replace default --------- with custom placeholder
        self.fields["category"].choices = [("", "Select Category")] + list(
            self.fields["category"].choices
        )
    
    def clean_proof(self):
        file = self.cleaned_data.get("proof")

        if file:
            # ✅ 1️⃣ File Size Validation (Limit: 10MB)
            max_size = 10 * 1024 * 1024  # 10MB
            if file.size > max_size:
                raise ValidationError("File size must be under 10MB.")

            # ✅ 2️⃣ File Extension Validation
            allowed_extensions = [
                ".jpg", ".jpeg", ".png", ".gif",
                ".mp4", ".mov", ".avi",
                ".pdf", ".txt", ".doc", ".docx"
            ]

            ext = os.path.splitext(file.name)[1].lower()

            if ext not in allowed_extensions:
                raise ValidationError(
                    "Unsupported file type. Allowed: Images, Videos, PDF, TXT, DOC."
                )

        return file
    
from django import forms
from .models import CitizenUpdate

class CitizenUpdateForm(forms.ModelForm):

    class Meta:
        model = CitizenUpdate
        fields = ["message", "proof"]

        widgets = {
            "message": forms.Textarea(attrs={
                "placeholder": "Add additional details (optional)"
            })
        }