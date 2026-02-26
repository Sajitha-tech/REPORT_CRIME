from django.urls import path
from .views import *

urlpatterns = [
    path("citizen/",citizen,name='citizen'),
    path("filecase/",file_case,name='filecase'),
     path('my-reports/', my_reports, name='my_reports'),
    path('report/<int:pk>/', report_detail, name='report_detail'),

]