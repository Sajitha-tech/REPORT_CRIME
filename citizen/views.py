
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth import login 
from django.contrib import messages
from .models import *
from .forms import ComplaintForm
from django.utils import timezone
from .forms import CitizenUpdateForm
# Create your views here.

from django.db.models import Q
from datetime import datetime

def citizen(request):

    user = request.user
    view = request.GET.get("view")

    title = request.GET.get("title")
    category = request.GET.get("category")
    year = request.GET.get("year")

    reports = Complaint.objects.filter(user=user)

    # 🔍 TITLE SEARCH
    if title:
        reports = reports.filter(title__icontains=title)

    # 🔍 CATEGORY FILTER
    if category:
        reports = reports.filter(category__icontains=category)

    # 🔍 YEAR FILTER
    if year:
        reports = reports.filter(created_at__year=year)

    # DASHBOARD COUNTS
    total_reports = reports.count()
    active_reports = reports.filter(status="INVESTIGATING").count()
    resolved_reports = reports.filter(status="RESOLVED").count()

    from datetime import datetime

    current_year = datetime.now().year
    years = list(range(current_year, current_year-5, -1))

    context = {
        "total_reports": total_reports,
        "active_reports": active_reports,
        "resolved_reports": resolved_reports,
        "reports": reports.order_by("-created_at"),
        "view": view,
        "title": title,
        "category": category,
        "year": year,
        "years": years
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
        user=request.user   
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

from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth import update_session_auth_hash

def edit_profile(request):

    user = request.user

    if request.method == "POST":

        action = request.POST.get("action")

        # ========================
        # UPDATE PROFILE
        # ========================

        if action == "update_profile":

            user.first_name = request.POST.get("first_name") or user.first_name
            user.last_name = request.POST.get("last_name") or user.last_name
            user.username = request.POST.get("username") or user.username
            user.email = request.POST.get("email") or user.email

            user.phone = request.POST.get("phone") or user.phone
            user.age = request.POST.get("age") or user.age
            user.gender = request.POST.get("gender") or user.gender

            user.address = request.POST.get("address") or user.address
            user.state = request.POST.get("state") or user.state
            user.district = request.POST.get("district") or user.district
            user.pincode = request.POST.get("pincode") or user.pincode

            user.save()

            messages.success(request, "Profile updated successfully.")

            return redirect("citizen_profile")

        # ========================
        # RESET PASSWORD
        # ========================

        elif action == "reset_password":

            new_password = request.POST.get("new_password")
            confirm_password = request.POST.get("confirm_password")

            if not new_password or not confirm_password:
                messages.error(request, "Please enter both password fields.")
                return redirect("edit_profile")

            if new_password != confirm_password:
                messages.error(request, "Passwords do not match.")
                return redirect("edit_profile")

            user.set_password(new_password)
            user.save()

            # keep user logged in
            update_session_auth_hash(request, user)

            messages.success(request, "Password updated successfully.")

            return redirect("citizen_profile")

    return render(request, "edit_profile.html", {"user": user})