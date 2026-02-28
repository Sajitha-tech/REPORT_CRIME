# adminpanel/urls.py

from django.urls import path
from .views import *

urlpatterns = [
    path('',admin_dashboard, name="admin_dashboard"),
    path('cases/', all_cases, name="admin_all_cases"),
    path('cases/<int:pk>/', admin_case_detail, name="admin_case_detail"),
    path('officer_list/',officer_list,name='officer_list'),
]