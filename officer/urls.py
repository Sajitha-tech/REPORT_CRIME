from django.urls import path
from .views import *

urlpatterns = [
    path('', officer_dashboard, name="officer_dashboard"),
    path('cases/', officer_cases, name="officer_cases"),
    path('cases/<int:id>/', officer_case_detail, name="officer_case_detail"),
    path('cases/<int:id>/manage/', manage_case, name="manage_case"),
    path('cases/<int:id>/update-status/', update_case_status, name="update_case_status"),
    path("case/<int:case_id>/request-clarification/",request_clarification,name="request_clarification"),
    path("profile/",officer_profile, name="officer_profile"),
    path("edit/", edit_profile, name="officer_edit_profile"),
]