from django.db import models
from employers.models import Employer


class Job(models.Model):
    employer = models.ForeignKey(
        Employer,
        on_delete=models.CASCADE,
        related_name="jobs"
    )

    title = models.CharField(max_length=200)

    description = models.TextField()

    location = models.CharField(max_length=150)

    salary = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    experience_required = models.PositiveIntegerField(default=0)

    job_type = models.CharField(
        max_length=50,
        choices=[
            ("Full Time", "Full Time"),
            ("Part Time", "Part Time"),
            ("Internship", "Internship"),
            ("Contract", "Contract"),
        ]
    )

    deadline = models.DateField()

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title