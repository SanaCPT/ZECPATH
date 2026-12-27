from django.db import models
from django.conf import settings




class Application(models.Model):

    STATUS_CHOICES = [
        ("Applied", "Applied"),
        ("Shortlisted", "Shortlisted"),
        ("Interview Scheduled", "Interview Scheduled"),
        ("Selected", "Selected"),
        ("Rejected", "Rejected"),
    ]


    candidate = models.ForeignKey(
        "candidates.Candidates",
        on_delete=models.CASCADE,
        related_name="applications"
    )


    job = models.ForeignKey(
        "jobs.Job",
        on_delete=models.CASCADE,
        related_name="applications"
    )


    resume_snapshot = models.FileField(
        upload_to="application_resumes/",
        blank=True,
        null=True
    )

    resume_data_snapshot = models.JSONField(
        default=dict,
        blank=True
    )


    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Applied",
        db_index=True
    )


    applied_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True
    )


    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "candidate",
                    "job"
                ],
                name="unique_candidate_job"
            )
        ]


        indexes = [

            models.Index(
                fields=[
                    "candidate",
                    "-applied_at"
                ]
            ),


            models.Index(
                fields=[
                    "job",
                    "status"
                ]
            )

        ]


    def __str__(self):

        return (
            f"{self.candidate.user.email}"
            f" - {self.job.title}"
        )

class ApplicationStatusHistory(models.Model):

    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="status_history"
    )

    old_status = models.CharField(
        max_length=50
    )

    new_status = models.CharField(
        max_length=50
    )

    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )

    changed_at = models.DateTimeField(
        auto_now_add=True
    )


    class Meta:

        indexes = [

            models.Index(
                fields=[
                    "application",
                    "-changed_at"
                ]
            )

        ]


    def __str__(self):

        return (
            f"{self.application.id}: "
            f"{self.old_status} → {self.new_status}"
        )

class ATSScore(models.Model):

    application = models.OneToOneField(
        Application,
        on_delete=models.CASCADE,
        related_name="ats_score"
    )

    score = models.FloatField(
        db_index=True
    )

    matched_skills = models.JSONField(
        default=list
    )

    skill_score = models.FloatField(
        default=0
    )

    experience_score = models.FloatField(
        default=0
    )

    education_score = models.FloatField(
        default=0
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True
    )


    class Meta:

        indexes = [

            models.Index(
                fields=[
                    "-score"
                ]
            ),

            models.Index(
                fields=[
                    "created_at"
                ]
            )

        ]


    def __str__(self):

        return (
            f"{self.application.candidate.user.email}"
            f" - {self.score}%"
        )
class AICandidateReport(models.Model):

    application = models.OneToOneField(
        Application,
        on_delete=models.CASCADE,
        related_name="ai_report"
    )

    report_data = models.JSONField(
        default=dict
    )

    generated_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return (
            f"AI Report - "
            f"{self.application.candidate.user.email}"
        )