from django.urls import path
from .views import *

urlpatterns = [
    path("citizen/",citizen,name='citizen'),
    path("filecase/",file_case,name='filecase'),
     path('my-reports/', my_reports, name='my_reports'),
    path('report/<int:pk>/', report_detail, name='report_detail'),
    path("complaint/<int:pk>/edit/",update_complaint, name="update_complaint"),
    path("complaint/<int:pk>/track/", track_case, name="track_case"),
    path("profile/",citizen_profile, name="citizen_profile"),
    path("edit/", edit_profile, name="edit_profile"),

]