
# Create your models here.
from django.db import models
from django.conf import settings
from citizen.models import Complaint


class CaseVerification(models.Model):

    VERIFICATION_STATUS = [
        ("PENDING", "Pending Review"),
        ("VERIFIED", "Verified"),
        ("INSUFFICIENT", "Insufficient Evidence"),
        ("REJECTED", "Rejected"),
    ]

    complaint = models.OneToOneField(
        Complaint,
        on_delete=models.CASCADE,
        related_name="verification"
    )

    officer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    status = models.CharField(
        max_length=20,
        choices=VERIFICATION_STATUS,
        default="PENDING"
    )

    notes = models.TextField(blank=True)

    verified_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.complaint.case_id} - {self.status}"
    

class CaseUpdate(models.Model):

    complaint = models.ForeignKey(
        Complaint,
        on_delete=models.CASCADE,
        related_name="updates"
    )

    posted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    message = models.TextField()

    attachment = models.FileField(
        upload_to="case_updates/",
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Update for {self.complaint.case_id}"