
from django.shortcuts import render,redirect
from django.contrib.auth import login as auth_login
from django.contrib import messages
from .models import *
from .forms import ComplaintForm
# Create your views here.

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