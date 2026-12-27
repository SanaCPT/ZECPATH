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

    skills = models.TextField(
        default="",
        help_text="Enter skills separated by commas"
    )
    minimum_ats_score = models.FloatField(
        default=70
    )
    location = models.CharField(max_length=150)

    salary = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    experience_required = models.PositiveIntegerField(default=0)

    vacancies = models.PositiveIntegerField(default=1)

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

class SavedJob(models.Model):
    candidate = models.ForeignKey(
        "candidates.Candidates",
        on_delete=models.CASCADE,
        related_name="saved_jobs"
    )

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name="saved_by"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )


    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "candidate",
                    "job"
                ],
                name="unique_saved_job"
            )
        ]


    def __str__(self):
        return (
            f"{self.candidate.user.email} "
            f"- {self.job.title}"
        )
