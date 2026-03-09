
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth import login 
from django.contrib import messages
from .models import *
from .forms import ComplaintForm
from django.utils import timezone
from .forms import CitizenUpdateForm
# Create your views here.

def citizen(request):
    user = request.user
    view = request.GET.get("view")
    search = request.GET.get("search")

    reports = Complaint.objects.filter(user=user)

    # 🔍 SEARCH FILTER
    if search:
        reports = reports.filter(
            title__icontains=search
        ) | reports.filter(
            category__icontains=search
        )

    total_reports = reports.count()
    active_reports = reports.filter(status="INVESTIGATING").count()
    resolved_reports = reports.filter(status="RESOLVED").count()

    context = {
        "total_reports": total_reports,
        "active_reports": active_reports,
        "resolved_reports": resolved_reports,
        "reports": reports.order_by("-created_at"),
        "view": view,
        "search": search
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

    return render(request, "filecase.html", {
        "form": form,
        "now": timezone.now()
    })

def my_reports(request):
    reports = Complaint.objects.filter(user=request.user).order_by('-created_at')
    return render(request, "my_reports.html", {"reports": reports})



from officer.models import CaseLog, CaseUpdate
from citizen.models import Complaint, CitizenUpdate
from django.shortcuts import render, get_object_or_404, redirect


def report_detail(request, pk):

    report = get_object_or_404(Complaint, pk=pk, user=request.user)

    # Officer activity logs
    logs = CaseLog.objects.filter(case=report).order_by("-timestamp")

    # Citizen updates
    updates = CitizenUpdate.objects.filter(
        complaint=report
    ).order_by("-created_at")

    latest_update = updates.first()

    officer_updates = CaseUpdate.objects.filter(
        complaint=report
    ).order_by("-created_at")

    if request.method == "POST":
        form = CitizenUpdateForm(request.POST, request.FILES)

        if form.is_valid():
            update = form.save(commit=False)
            update.complaint = report
            update.save()

            return redirect("report_detail", pk=report.pk)

    else:
        form = CitizenUpdateForm()

    context = {
        "report": report,
        "logs": logs,
        "form": form,
        "updates": updates,
        "latest_update": latest_update,
        "officer_updates": officer_updates   
    }

    return render(request, "report_detail.html", context)

from django.core.mail import send_mail
from django.conf import settings

def update_complaint(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk, user=request.user)

    if request.method == "POST":
        form = ComplaintForm(request.POST, request.FILES, instance=complaint)

        # Disable fields
        form.fields["title"].disabled = True
        form.fields["location"].disabled = True
        form.fields["category"].disabled = True

        if form.is_valid():
            updated_complaint = form.save()

            # 🔔 SEND EMAIL TO ASSIGNED OFFICER
            officer = updated_complaint.assigned_officer

            if officer and officer.email:

                subject = f"Case Updated by Citizen - {updated_complaint.case_id}"

                message = f"""
                Dear Officer {officer.username},

                The citizen has updated the case:

                Case ID: {updated_complaint.case_id}
                Title: {updated_complaint.title}

                Please login to review the changes.

                Regards,
                Crime Portal System
                """

                send_mail(
                    subject,
                    message,
                    settings.EMAIL_HOST_USER,
                    [officer.email],
                    fail_silently=False,
                )

            return redirect("citizen")

    else:
        form = ComplaintForm(instance=complaint)
        form.fields["title"].disabled = True
        form.fields["location"].disabled = True
        form.fields["category"].disabled = True

    return render(request, "filecase.html", {"form": form})

from officer.models import CaseLog  

def track_case(request, pk):
    complaint = get_object_or_404(
        Complaint,
        pk=pk,
        user=request.user   # security: only owner can view
    )

    logs = CaseLog.objects.filter(case=complaint)

    return render(request, "track_case.html", {
        "complaint": complaint,
        "logs": logs
    })

def citizen_profile(request):
    user = request.user

    context = {
        "user": user
    }

    return render(request, "profile.html", context)

def edit_profile(request):
    user = request.user

    if request.method == "POST":
        user.address = request.POST.get("address")
        user.save()
        return redirect("citizen_profile")

    return render(request, "edit_profile.html", {"user": user})
