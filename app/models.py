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
from django.db import models
from django.conf import settings


from django.db import models
from django.conf import settings
import datetime

class Complaint(models.Model):

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("INVESTIGATING", "Investigating"),
        ("RESOLVED", "Resolved"),
    ]

    CATEGORY_CHOICES = [
        ("THEFT", "Theft"),
        ("ASSAULT", "Assault"),
        ("CYBER", "Cyber Crime"),
        ("FRAUD", "Fraud"),
        ("OTHER", "Other"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="complaints"
    )

    case_id = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)

    proof = models.FileField(upload_to="complaint_proofs/", blank=True, null=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.case_id:
            year = datetime.datetime.now().year
            last = Complaint.objects.filter(case_id__startswith=f"CASE-{year}").count() + 1
            self.case_id = f"CASE-{year}-{str(last).zfill(3)}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.case_id