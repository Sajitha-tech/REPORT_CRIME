from django.db.models import Count
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from authentication.models import User
from citizen.models import Complaint
from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.conf import settings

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
                send_mail(
                    subject=f"Case Update - {complaint.case_id}",
                    message=f"""
                Hello {complaint.user.username},

                Your complaint has been assigned to an investigating officer.

                Case ID: {complaint.case_id}
                Status: Under Investigation

                We will notify you when further updates occur.

                CrimeSync System
                """,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[complaint.user.email],
                    fail_silently=False,
                )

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


@login_required
def admin_case_detail(request, pk):

    if request.user.role != "ADMIN":
        return HttpResponseForbidden("Not authorized")

    case = get_object_or_404(Complaint, pk=pk)

    return render(request, "admin_case_detail.html", {
        "case": case
    })