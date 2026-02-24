from django.urls import path
from .views import *

urlpatterns = [
    path("",home,name='home'),
    path("login/", login ,name='login'),
    path("logout/",logout,name='logout'),
    path("signup/", signup ,name='signup'),
    path("citizen/",citizen,name='citizen'),
    path("filecase/",file_case,name='filecase'),




]
    
  
