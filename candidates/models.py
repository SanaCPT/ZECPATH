from django.db import models
from django.conf import settings
from django.core.validators import FileExtensionValidator


class Candidates(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="candidate_profile"
    )

    phone = models.CharField(max_length=15)

    skills = models.TextField()

    experience = models.PositiveIntegerField(
        default=0,
        help_text="Experience in years"
    )

    education = models.CharField(max_length=200)

    resume = models.FileField(
        upload_to="resumes/",
        validators=[
            FileExtensionValidator(
                allowed_extensions=['pdf', 'doc', 'docx']
            )
        ],
        blank=True,
        null=True
    )

    linkedin = models.URLField(
        blank=True,
        null=True
    )

    expected_salary = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    city = models.CharField(
        max_length=100,
        blank=True
    )

    country = models.CharField(
        max_length=100,
        blank=True
    )

    is_deleted = models.BooleanField(
        default=False
    )

    is_available_for_call = models.BooleanField(
        default=True,
        db_index=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.user.email

