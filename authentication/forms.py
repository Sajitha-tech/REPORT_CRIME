from django import forms
from .models import User
from django.contrib.auth import authenticate

# =========================
# LOGIN FORM
# =========================
from django.contrib.auth import login as auth_login
from django.shortcuts import render, redirect
from django.contrib import messages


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
# BASE SIGNUP FORM
# =========================

class BaseSignupForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-input"})
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-input"})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Automatically apply form-input class to all fields
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-input"

    def clean_username(self):
        username = self.cleaned_data.get("username")
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username already exists!")
        return username

    def clean(self):
        cleaned_data = super().clean()   # ✅ THIS WAS MISSING ()

        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        # ✅ Password length validation
        if password and len(password) < 6:
            raise forms.ValidationError("Password must be at least 6 characters long.")

        # ✅ Password match validation
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match")

        return cleaned_data

# =========================
# CITIZEN SIGNUP
# =========================

class CitizenSignupForm(BaseSignupForm):
    class Meta:
        model = User
        fields = ["username", "email", "phone", "address"]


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

    class Meta:
        model = User
        fields = ["username", "email", "phone", "designation"]



