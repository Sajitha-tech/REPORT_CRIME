from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):

    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('OFFICER', 'Officer'),
        ('CITIZEN', 'Citizen'),
    )

    GENDER_CHOICES = (
        ('MALE', 'Male'),
        ('FEMALE', 'Female'),
        ('OTHER', 'Other'),
    )
    
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
     
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)

    age = models.PositiveIntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)

    district = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)

   

    # Officer Fields
    designation = models.CharField(max_length=100, blank=True, null=True)
    police_station = models.CharField(max_length=150, blank=True, null=True)

  
    def __str__(self):
      return self.full_name

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = 'ADMIN'
        super().save(*args, **kwargs)