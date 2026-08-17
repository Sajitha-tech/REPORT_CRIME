from django.shortcuts import render,redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from citizen.models import Complaint,CitizenUpdate
from  .models import *
from django.core.mail import send_mail
from django.conf import settings

@login_required
def officer_dashboard(request):

    if request.user.role != "OFFICER":
        return HttpResponseForbidden("Not authorized")

    cases = Complaint.objects.filter(
        assigned_officer=request.user
    ).order_by("-created_at")

    total_assigned = cases.count()
    active_cases = cases.filter(status="INVESTIGATING").count()
    resolved_cases = cases.filter(status="RESOLVED").count()

    return render(request, "officer.html", {
        "cases": cases,
        "total_assigned": total_assigned,
        "active_cases": active_cases,
        "resolved_cases": resolved_cases,
    })

from django.shortcuts import get_object_or_404


def officer_case_detail(request, id):
    if request.user.role != "OFFICER":
        return HttpResponseForbidden("Not authorized")

    case = get_object_or_404(
        Complaint,
        id=id,
        assigned_officer=request.user
    )

    return render(request, "officer_case_detail.html", {
        "case": case
    })

def officer_cases(request):
    if request.user.role != "OFFICER":
        return HttpResponseForbidden("Not authorized")

    cases = Complaint.objects.filter(
        assigned_officer=request.user
    ).order_by("-created_at")

    return render(request, "officer_cases.html", {
        "cases": cases
    })



def officer_case_detail(request, id):

    if request.user.role != "OFFICER":
        return HttpResponseForbidden("Not authorized")

    case = get_object_or_404(
        Complaint,
        id=id,
        assigned_officer=request.user
    )

    citizen_updates = CitizenUpdate.objects.filter(
        complaint=case
    ).order_by("-created_at")

    officer_updates = CaseUpdate.objects.filter(
        complaint=case
    ).order_by("-created_at")

    logs = CaseLog.objects.filter(
        case=case
    ).order_by("-timestamp")

    return render(request, "officer_case_detail.html", {
        "case": case,
        "citizen_updates": citizen_updates,
        "officer_updates": officer_updates,
        "logs": logs
    })


def update_case_status(request, id):
    case = get_object_or_404(Complaint, id=id, assigned_officer=request.user)

    new_status = request.POST.get("status")
    case.status = new_status
    case.save()

    return redirect("officer_cases")
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden
from django.core.mail import send_mail
from django.conf import settings

from citizen.models import Complaint, CitizenUpdate
from officer.models import CaseLog, CaseUpdate


def manage_case(request, id):

    if request.user.role != "OFFICER":
        return HttpResponseForbidden("Not authorized")

    case = get_object_or_404(
        Complaint,
        id=id,
        assigned_officer=request.user
    )

    if request.method == "POST":

        messages_for_email = []

        note = request.POST.get("note")
        if note:
            CaseLog.objects.create(
                case=case,
                officer=request.user,
                action_type="NOTE",
                message=note
            )
            messages_for_email.append(f"Officer Note: {note}")

        evidence_response = request.POST.get("evidence_response")
        if evidence_response:
            CaseLog.objects.create(
                case=case,
                officer=request.user,
                action_type="EVIDENCE",
                message=f"Evidence marked as: {evidence_response}"
            )
            messages_for_email.append(f"Evidence Review: {evidence_response}")

       
        status = request.POST.get("status")
        if status:
            case.status = status
            case.save()

            CaseLog.objects.create(
                case=case,
                officer=request.user,
                action_type="STATUS",
                message=f"Status updated to {case.get_status_display()}"
            )

            messages_for_email.append(
                f"Case Status Updated To: {case.get_status_display()}"
            )

       
        case_update = request.POST.get("case_update")
        if case_update:
            CaseLog.objects.create(
                case=case,
                officer=request.user,
                action_type="UPDATE",
                message=case_update
            )

            messages_for_email.append(f"Case Update: {case_update}")

     
        finding_message = request.POST.get("finding_message")
        finding_file = request.FILES.get("finding_file")

        if finding_message or finding_file:
            CaseUpdate.objects.create(
                complaint=case,
                posted_by=request.user,
                message=finding_message,
                attachment=finding_file
            )

            messages_for_email.append("Officer uploaded new investigation evidence.")


        if messages_for_email:

            full_message = "\n\n".join(messages_for_email)

            send_mail(
                subject=f"Update on Your Case {case.case_id}",
                message=f"""
Dear {case.user.username},

There has been an update on your case.

{full_message}

You can log in to view full details.

Regards,
Crime Investigation Department
""",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[case.user.email],
                fail_silently=False,
            )

        return redirect("manage_case", id=case.id)

 
    logs = CaseLog.objects.filter(case=case)

    citizen_updates = CitizenUpdate.objects.filter(
        complaint=case
    ).order_by("-created_at")

    officer_updates = CaseUpdate.objects.filter(
        complaint=case
    ).order_by("-created_at")

    context = {
        "case": case,
        "logs": logs,
        "citizen_updates": citizen_updates,
        "officer_updates": officer_updates
    }

    return render(request, "manage_case.html", context)

from .models import Complaint
from django.shortcuts import get_object_or_404

def request_clarification(request, case_id):
    complaint = get_object_or_404(Complaint, id=case_id)

    subject = "Evidence Requires Clarification"
    message = f"""
    Dear {complaint.user.username},

    The evidence submitted for Case ID {complaint.case_id} is not sufficient.

    Please log in and give more clarifications.

    Visit your dashboard to update the case.

    Regards,
    Crime Investigation Department
    """

    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [complaint.user.email],
        fail_silently=False,
    )
    return redirect("officer_dashboard")


def officer_profile(request):

    user = request.user

    total_cases = Complaint.objects.filter(
        assigned_officer=user
    ).count()

    resolved_cases = Complaint.objects.filter(
        assigned_officer=user,
        status="RESOLVED"
    ).count()

    context = {
        "user": user,
        "total_cases": total_cases,
        "resolved_cases": resolved_cases
    }

    return render(request, "officer_profile.html", context)


from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth import get_user_model
import re

User = get_user_model()

def edit_profile(request):
    user = request.user

    if request.method == "POST":

        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        username = request.POST.get("username")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        designation = request.POST.get("designation")
        police_station = request.POST.get("police_station")
        state = request.POST.get("state")
        district = request.POST.get("district")

        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")

        # ----------------------------
        # REQUIRED FIELD VALIDATION
        # ----------------------------

        if not first_name or not last_name:
            messages.error(request, "First name and last name are required.")
            return redirect("officer_edit_profile")

        if not username:
            messages.error(request, "Username is required.")
            return redirect("officer_edit_profile")

        if not email:
            messages.error(request, "Email is required.")
            return redirect("officer_edit_profile")

        # ----------------------------
        # EMAIL VALIDATION
        # ----------------------------

        email_regex = r'^\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'

        if not re.match(email_regex, email):
            messages.error(request, "Enter a valid email address.")
            return redirect("officer_edit_profile")

        # ----------------------------
        # PHONE VALIDATION
        # ----------------------------

        if phone and not re.fullmatch(r'[6-9]\d{9}', phone):
            messages.error(request, "Enter a valid 10-digit phone number.")
            return redirect("officer_edit_profile")

        # ----------------------------
        # USERNAME UNIQUE CHECK
        # ----------------------------

        if User.objects.exclude(id=user.id).filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return redirect("officer_edit_profile")

        # ----------------------------
        # EMAIL UNIQUE CHECK
        # ----------------------------

        if User.objects.exclude(id=user.id).filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect("officer_edit_profile")

        # ----------------------------
        # PASSWORD VALIDATION
        # ----------------------------

        if new_password:

            if new_password != confirm_password:
                messages.error(request, "Passwords do not match.")
                return redirect("officer_edit_profile")

            if len(new_password) < 6:
                messages.error(request, "Password must be at least 6 characters.")
                return redirect("officer_edit_profile")

            user.set_password(new_password)
            update_session_auth_hash(request, user)

        # ----------------------------
        # SAVE USER
        # ----------------------------

        user.first_name = first_name
        user.last_name = last_name
        user.username = username
        user.email = email
        user.phone = phone
        user.designation = designation
        user.police_station = police_station
        user.state = state
        user.district = district

        user.save()

        messages.success(request, "Profile updated successfully.")

        return redirect("officer_profile")

    return render(request, "officer_edit_profile.html", {"user": user})