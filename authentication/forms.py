from django import forms
from .models import User
from django.contrib.auth import authenticate


# =========================
# LOGIN FORM
# =========================

class LoginForm(forms.Form):

    username = forms.CharField(
        widget=forms.TextInput(attrs={
            "class": "form-input",
            "placeholder": "Username"
        })
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": "form-input",
            "placeholder": "Password"
        })
    )

    def clean(self):
        cleaned_data = super().clean()

        username = cleaned_data.get("username")
        password = cleaned_data.get("password")

        if username and password:
            user = authenticate(username=username, password=password)

            if not user:
                raise forms.ValidationError("Invalid username or password")

            cleaned_data["user"] = user

        return cleaned_data


# =========================
# STATE CHOICES
# =========================

STATE_CHOICES = [
("", "Select State"),
("Kerala", "Kerala"),
("Tamil Nadu", "Tamil Nadu"),
("Karnataka", "Karnataka"),
("Andhra Pradesh", "Andhra Pradesh"),
("Maharashtra", "Maharashtra"),
("Delhi", "Delhi"),
("Uttar Pradesh", "Uttar Pradesh"),
("Other", "Other")
]


# =========================
# BASE SIGNUP FORM
# =========================

class BaseSignupForm(forms.ModelForm):

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-input"})
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-input"})
    )

    class Meta:
        model = User
        fields = ["username", "email", "phone"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs["class"] = "form-input"

    def clean_username(self):

        username = self.cleaned_data.get("username")

        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username already exists!")

        return username

    def clean(self):

        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and len(password) < 6:
            raise forms.ValidationError(
                "Password must be at least 6 characters long."
            )

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match")

        return cleaned_data


# =========================
# CITIZEN SIGNUP
# =========================

class CitizenSignupForm(BaseSignupForm):

    state = forms.ChoiceField(
        choices=STATE_CHOICES,
        widget=forms.Select(attrs={
            "class": "form-input",
            "id": "id_state"
        })
    )

    district = forms.CharField(
        widget=forms.Select(attrs={
            "class": "form-input",
            "id": "id_district"
        })
    )

    class Meta:
        model = User
        fields = [
           "first_name",
            "last_name",
            "username",
            "email",
            "address",
            "phone",
            "age",
            "gender",
            "state",
            "district",
            "pincode"
        ]


# =========================
# OFFICER SIGNUP
# =========================

class OfficerSignupForm(BaseSignupForm):

    DESIGNATION_CHOICES = [
        ("Constable", "Constable"),
        ("Sub Inspector", "Sub Inspector"),
        ("Inspector", "Inspector"),
        ("DSP", "DSP"),
        ("SP", "SP"),
    ]

    designation = forms.ChoiceField(
        choices=DESIGNATION_CHOICES,
        widget=forms.Select(attrs={"class": "form-input"})
    )

    state = forms.ChoiceField(
        choices=STATE_CHOICES,
        widget=forms.Select(attrs={
            "class": "form-input",
            "id": "id_state"
        })
    )

    district = forms.CharField(
        widget=forms.Select(attrs={
            "class": "form-input",
            "id": "id_district"
        })
    )

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "username",
            "email",
            "phone",
            "designation",
            "police_station",
            "state",
            "district"
        ]