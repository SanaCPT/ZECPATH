from django.db import models
from accounts.models import User


class Resume(models.Model):

    candidate = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="resumes"
    )

    file = models.FileField(
        upload_to="resumes/"
    )

    extracted_text = models.TextField(
        blank=True
    )

    cleaned_text = models.TextField(
        blank=True
    )

    extracted_data = models.JSONField(
        default=dict,
        blank=True
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )


    def __str__(self):
        return self.candidate.email