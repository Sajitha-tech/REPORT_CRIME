from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from citizen.models import Complaint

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