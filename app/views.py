from django.shortcuts import render,redirect
from django.contrib import auth 
from django.contrib.auth import authenticate
from django.contrib.auth import login as auth_login
from django.contrib import messages
from .models import *
from .forms import CitizenSignupForm, OfficerSignupForm,LoginForm,ComplaintForm


def home(request):
    return render(request,'home.html')

def login(request):
    role = request.GET.get("role", "CITIZEN")

    if request.method == "POST":
        form = LoginForm(request.POST)

        if form.is_valid():
            user = form.cleaned_data["user"]
            auth_login(request, user)

            if user.role == "CITIZEN":
                return redirect("citizen")
            elif user.role in ["OFFICER", "ADMIN"]:
                return redirect("home")

    else:
        form = LoginForm()

    return render(request, "login.html", {
        "form": form,
        "role": role
    })

def logout(request):
    auth.logout(request)
    return redirect('home')




def signup(request):
    role = request.GET.get("role")

    if role == "OFFICER":
        form_class = OfficerSignupForm
    else:
        form_class = CitizenSignupForm
        role = "CITIZEN"

    if request.method == "POST":
        form = form_class(request.POST)

        if form.is_valid():
            user = form.save(commit=False)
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

def citizen(request):
    user = request.user

    reports = Complaint.objects.filter(user=user)

    total_reports = reports.count()
    active_reports = reports.filter(status="INVESTIGATING").count()
    resolved_reports = reports.filter(status="RESOLVED").count()

    context = {
        "total_reports": total_reports,
        "active_reports": active_reports,
        "resolved_reports": resolved_reports,
        "reports": reports.order_by("-created_at")[:5],
    }

    return render(request, "citizen.html", context)

from .forms import ComplaintForm

def file_case(request):
    if request.method == "POST":
        form = ComplaintForm(request.POST, request.FILES)
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.user = request.user
            complaint.save()
            return redirect("citizen")
    else:
        form = ComplaintForm()

    return render(request, "filecase.html", {"form": form})