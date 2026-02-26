
from django.urls import path
from .views import *

urlpatterns = [
    path('',officer_dashboard, name="officer"),
]