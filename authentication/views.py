from django.shortcuts import render,redirect
from django.contrib import auth 
from django.contrib.auth import login as auth_login
from django.contrib import messages
from .models import *
from .forms import CitizenSignupForm, OfficerSignupForm,LoginForm
from django.core.mail import send_mail
from django.contrib.auth import get_user_model
import random

def home(request):
    return render(request,'home.html')

from django.http import HttpResponseForbidden
from django.shortcuts import redirect, render
from django.contrib.auth import login as auth_login

from django.contrib.auth import login as auth_login
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import LoginForm


def login(request):

    if request.method == "POST":
        form = LoginForm(request.POST)

        if form.is_valid():
            user = form.cleaned_data.get("user")

            if user is not None:
                auth_login(request, user)

                # Redirect based on role
                if user.role == "CITIZEN":
                    return redirect("citizen")

                elif user.role == "OFFICER":
                    return redirect("officer_dashboard")

                elif user.role == "ADMIN":
                    return redirect("admin_dashboard")

                else:
                    messages.error(request, "Invalid user role.")
                    return redirect("login")

        else:
            messages.error(request, "Invalid username or password.")

    else:
        form = LoginForm()

    return render(request, "login.html", {"form": form})

def logout(request):
    auth.logout(request)
    return redirect('home')




def signup(request):

    role = request.GET.get("role")

    # If role not selected → show role selection
    if not role:
        return render(request, "signup.html")

    # Select form
    if role == "OFFICER":
        form_class = OfficerSignupForm
    else:
        role = "CITIZEN"
        form_class = CitizenSignupForm

    if request.method == "POST":

        form = form_class(request.POST)

        if form.is_valid():

            user = form.save(commit=False)

            # Handle Other State
            state = request.POST.get("state")
            other_state = request.POST.get("other_state")

            if state == "Other" and other_state:
                user.state = other_state
            else:
                user.state = state

            # Handle Manual District
            district = request.POST.get("district")
            manual_district = request.POST.get("manual_district")

            if manual_district:
                user.district = manual_district
            else:
                user.district = district

            user.role = role
            user.set_password(form.cleaned_data["password"])

            user.save()

            return redirect("login")

    else:
        form = form_class()

    return render(request, "signup.html", {
        "form": form,
        "role": role
    })

User = get_user_model()

def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get("email")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            messages.error(request, "Email not registered")
            return redirect("forgot_password")

        otp = random.randint(100000, 999999)

        request.session['reset_email'] = email
        request.session['reset_otp'] = str(otp)

        send_mail(
            subject="CRIMESYNC – Password Reset OTP Verification",
            message=f"""
Dear User,

We received a request to reset your password.

Your One-Time Password (OTP) is:

🔐 {otp}

Do not share this code.

Team CRIMESYNC
""",
            from_email="your_email@gmail.com",
            recipient_list=[email],
        )

        return redirect("verify_otp")

    return render(request, "forgot_password.html")


def verify_otp(request):
    if request.method == "POST":
        entered_otp = request.POST.get("otp")
        session_otp = request.session.get("reset_otp")

        if entered_otp == session_otp:
            return redirect("reset_password")
        else:
            messages.error(request, "Invalid OTP")

    return render(request, "verify_otp.html")


def reset_password(request):
    if request.method == "POST":
        password = request.POST.get("password")
        confirm = request.POST.get("confirm_password")

        if password != confirm:
            messages.error(request, "Passwords do not match")
            return redirect("reset_password")

        email = request.session.get("reset_email")
        user = User.objects.get(email=email)

        user.set_password(password)
        user.save()

        request.session.flush()  # clear OTP session

        messages.success(request, "Password reset successful")
        return redirect("login")

    return render(request, "reset_password.html")



