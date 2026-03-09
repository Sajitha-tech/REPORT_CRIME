from django.db.models import Count
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from authentication.models import User
from citizen.models import Complaint,CitizenUpdate
from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.conf import settings
from officer.models import CaseUpdate,CaseLog

@login_required
def admin_dashboard(request):

    if request.user.role != "ADMIN":
        return HttpResponseForbidden("Not authorized")

    # ===== Inline Assignment Handling =====
    if request.method == "POST":
        complaint_id = request.POST.get("complaint_id")
        officer_id = request.POST.get("officer_id")
        new_status = request.POST.get("status")

        complaint = get_object_or_404(Complaint, id=complaint_id)
        officer = get_object_or_404(User, id=officer_id, role="OFFICER")
         # ===== STATUS UPDATE =====
        if new_status:
                complaint.status = new_status
                complaint.save()
                return redirect("admin_dashboard")

        # Conflict check
        if complaint.user != officer:
            active_cases = Complaint.objects.filter(
                assigned_officer=officer,
                status="INVESTIGATING"
            ).count()

            if active_cases < 5:
                complaint.assigned_officer = officer
                complaint.status = "INVESTIGATING"
                complaint.save()
                                # ===== SEND EMAIL TO OFFICER =====
                send_mail(
                    subject=f"New Case Assigned - {complaint.case_id}",
                    message=f"""
                Hello {officer.username},

                You have been assigned a new case.

                Case ID: {complaint.case_id}
                Title: {complaint.title}
                Category: {complaint.get_category_display()}

                Please log in to the system to review the case.

                CrimeSync System
                """,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[officer.email],
                    fail_silently=False,
                )

                # ===== SEND EMAIL TO CITIZEN =====
               
        return redirect("admin_dashboard")

    # ===== Dashboard Data =====
    complaints = Complaint.objects.all().order_by("-created_at")

    total_cases = complaints.count()
    pending_cases = complaints.filter(status="PENDING").count()
    investigating_cases = complaints.filter(status="INVESTIGATING").count()
    active_officers = User.objects.filter(role="OFFICER").count()

    from django.db.models import Q

    officers = User.objects.filter(role="OFFICER").annotate(
                active_cases=Count(
                    "assigned_cases",
                    filter=Q(assigned_cases__status="INVESTIGATING")
                )
            )

    context = {
        "complaints": complaints,
        "officers": officers,
        "total_cases": total_cases,
        "pending_cases": pending_cases,
        "investigating_cases": investigating_cases,
        "active_officers": active_officers,
    }

    return render(request, "admin_dashboard.html", context)


@login_required
def all_cases(request):

    if request.user.role != "ADMIN":
        return HttpResponseForbidden("Not authorized")

    cases = Complaint.objects.all().order_by("-created_at")

    return render(request, "admin_all_cases.html", {
        "cases": cases
    })


def admin_case_detail(request, pk):

    if request.user.role != "ADMIN":
        return HttpResponseForbidden()

    case = get_object_or_404(Complaint, pk=pk)

    citizen_updates = CitizenUpdate.objects.filter(
        complaint=case
    ).order_by("-created_at")

    officer_updates = CaseUpdate.objects.filter(
        complaint=case
    ).order_by("-created_at")

    logs = CaseLog.objects.filter(
        case=case
    ).order_by("-timestamp")

    return render(request,"admin_case_detail.html",{
        "case":case,
        "citizen_updates":citizen_updates,
        "officer_updates":officer_updates,
        "logs":logs
    })

from django.shortcuts import render
from django.contrib.auth import get_user_model

User = get_user_model()

def officer_list(request):
    officers = User.objects.filter(role="OFFICER").prefetch_related("assigned_cases")

    return render(request, "officer_list.html", {
        "officers": officers
    })

@login_required
def citizen_list(request):

    if request.user.role != "ADMIN":
        return HttpResponseForbidden("Not authorized")

    citizens = User.objects.filter(role="CITIZEN").prefetch_related("complaints")

    return render(request, "citizen_list.html", {
        "citizens": citizens
    })

@login_required
def citizen_detail(request,id):

    citizen = get_object_or_404(User,id=id,role="CITIZEN")

    cases = Complaint.objects.filter(user=citizen)

    return render(request,"citizen_detail.html",{
        "citizen":citizen,
        "cases":cases
    })


@login_required
def officer_detail(request,id):

    officer = get_object_or_404(User,id=id,role="OFFICER")

    cases = Complaint.objects.filter(assigned_officer=officer)

    return render(request,"officer_details.html",{
        "officer":officer,
        "cases":cases
    })