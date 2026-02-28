from django.shortcuts import render,redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from citizen.models import Complaint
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

def update_case_status(request, id):
    case = get_object_or_404(Complaint, id=id, assigned_officer=request.user)

    new_status = request.POST.get("status")
    case.status = new_status
    case.save()

    return redirect("officer_cases")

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

            # 1️⃣ Officer Note
            note = request.POST.get("note")
            if note:
                CaseLog.objects.create(
                    case=case,
                    officer=request.user,
                    action_type="NOTE",
                    message=note
                )
                messages_for_email.append(f"Officer Note: {note}")

            # 2️⃣ Evidence Review
            evidence_response = request.POST.get("evidence_response")
            if evidence_response:
                CaseLog.objects.create(
                    case=case,
                    officer=request.user,
                    action_type="EVIDENCE",
                    message=f"Evidence marked as: {evidence_response}"
                )
                messages_for_email.append(f"Evidence Review: {evidence_response}")

            # 3️⃣ Status Update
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

            # 4️⃣ Case Progress Update
            case_update = request.POST.get("case_update")
            if case_update:
                CaseLog.objects.create(
                    case=case,
                    officer=request.user,
                    action_type="UPDATE",
                    message=case_update
                )
                messages_for_email.append(f"Case Update: {case_update}")

            # 📧 SEND EMAIL IF ANY UPDATE EXISTS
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

    return render(request, "manage_case.html", {
        "case": case,
        "logs": logs
    })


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