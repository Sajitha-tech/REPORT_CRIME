from django.db import models
from django.conf import settings
import datetime

class Complaint(models.Model):

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("INVESTIGATING", "Investigating"),
        ("RESOLVED", "Resolved"),
        ("REJECTED","Rejected")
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

    # 🔥 NEW FIELD
    assigned_officer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_cases",
        limit_choices_to={"role": "OFFICER"}  # only officers selectable
    )

    case_id = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=255, blank=True, null=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    proof = models.FileField(upload_to="complaint_proofs/", blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.case_id:
            year = datetime.datetime.now().year
            last = Complaint.objects.filter(case_id__startswith=f"CASE-{year}").count() + 1
            self.case_id = f"CASE-{year}-{str(last).zfill(3)}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.case_id
    
class CitizenUpdate(models.Model):

    complaint = models.ForeignKey(
        Complaint,
        on_delete=models.CASCADE,
        related_name="citizen_updates"
    )

    message = models.TextField(blank=True, null=True)

    proof = models.FileField(
        upload_to="citizen_updates/",
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Update for {self.complaint.case_id}"