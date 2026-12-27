from django.db import models
from django.conf import settings


class Employer(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="employer_profile"
    )

    company_name = models.CharField(max_length=200)

    website = models.URLField(
        blank=True,
        null=True
    )

    location = models.CharField(max_length=150)

    industry = models.CharField(
        max_length=100,
        blank=True
    )

    company_domain = models.CharField(
        max_length=150,
        blank=True
    )

    company_size = models.CharField(
        max_length=50,
        blank=True
    )

    is_verified = models.BooleanField(
        default=False
    )

    is_deleted = models.BooleanField(
        default=False
    )

    description = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.company_name

