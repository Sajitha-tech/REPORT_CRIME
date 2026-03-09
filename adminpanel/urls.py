# adminpanel/urls.py

from django.urls import path
from .views import *

urlpatterns = [
    path('',admin_dashboard, name="admin_dashboard"),
    path('cases/', all_cases, name="admin_all_cases"),
    path('cases/<int:pk>/', admin_case_detail, name="admin_case_detail"),
    path('officer_list/',officer_list,name='officer_list'),
    path("citizens/",citizen_list,name="citizen_list"),
    path("citizen/<int:id>/",citizen_detail,name="citizen_detail"),
    path("officer/<int:id>/",officer_detail,name="officer_detail"),
]