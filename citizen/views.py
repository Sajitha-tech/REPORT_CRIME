
from django.shortcuts import render,redirect,get_object_or_404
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
    view = request.GET.get("view")
    context = {
        "total_reports": total_reports,
        "active_reports": active_reports,
        "resolved_reports": resolved_reports,
        "reports": reports.order_by("-created_at")[:5],
         "view": view,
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

def my_reports(request):
    reports = Complaint.objects.filter(user=request.user).order_by('-created_at')
    return render(request, "my_reports.html", {"reports": reports})



def report_detail(request, pk):
    report = get_object_or_404(Complaint, pk=pk, user=request.user)
    return render(request, "report_detail.html", {"report": report})