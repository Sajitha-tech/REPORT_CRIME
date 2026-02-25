from django.urls import path
from .views import *

urlpatterns = [
    path("citizen/",citizen,name='citizen'),
    path("filecase/",file_case,name='filecase'),

]