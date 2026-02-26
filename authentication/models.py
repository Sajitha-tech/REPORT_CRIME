from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):

    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('OFFICER', 'Officer'),
        ('CITIZEN', 'Citizen'),
    )

    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    # Common fields
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)

    # Officer-only field
    designation = models.CharField(max_length=100, blank=True,null=True)
    def save(self, *args, **kwargs):
        # 🔥 If superuser → force role to ADMIN
        if self.is_superuser:
            self.role = 'ADMIN'
        super().save(*args, **kwargs)