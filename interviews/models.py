from django.db import models

from applications.models import Application


class Interview(models.Model):

    STATUS_CHOICES = [
        ("Scheduled", "Scheduled"),
        ("Completed", "Completed"),
        ("Cancelled", "Cancelled"),
        ("Rescheduled", "Rescheduled"),
    ]


    TYPE_CHOICES = [
        ("Online", "Online"),
        ("Offline", "Offline"),
    ]


    application = models.OneToOneField(
        Application,
        on_delete=models.CASCADE,
        related_name="interview"
    )


    interview_date = models.DateTimeField()


    interview_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default="Online"
    )


    meeting_link = models.URLField(
        blank=True,
        null=True
    )


    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Scheduled"
    )


    created_at = models.DateTimeField(
        auto_now_add=True
    )


    def __str__(self):
        return (
            f"{self.application.job.title} "
            f"- {self.status}"
        )

class AICall(models.Model):

    STATUS_CHOICES = [
        ("Queued", "Queued"),
        ("In Progress", "In Progress"),
        ("Completed", "Completed"),
        ("Failed", "Failed"),
    ]

    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="ai_calls"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Queued",
        db_index=True
    )

    scheduled_at = models.DateTimeField(
        null=True,
        blank=True
    )

    started_at = models.DateTimeField(
        null=True,
        blank=True
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    retry_count = models.PositiveIntegerField(
        default=0
    )

    failure_reason = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return (
            f"AI Call - "
            f"{self.application.candidate.user.email} - "
            f"{self.status}"
        )

class AIInterviewSession(models.Model):

    STATUS_CHOICES = [
        ("Started", "Started"),
        ("In Progress", "In Progress"),
        ("Completed", "Completed"),
        ("Failed", "Failed"),
    ]

    ai_call = models.OneToOneField(
        AICall,
        on_delete=models.CASCADE,
        related_name="session"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Started"
    )

    started_at = models.DateTimeField(
        auto_now_add=True
    )

    ended_at = models.DateTimeField(
        null=True,
        blank=True
    )

    transcript = models.JSONField(
        default=list,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return (
            f"AI Session - "
            f"{self.ai_call.application.id} - "
            f"{self.status}"
        )
class AIQuestion(models.Model):

    session = models.ForeignKey(
        AIInterviewSession,
        on_delete=models.CASCADE,
        related_name="questions"
    )

    question_text = models.TextField()

    question_order = models.PositiveIntegerField()

    asked_at = models.DateTimeField(
        auto_now_add=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return (
            f"Question {self.question_order} "
            f"- Session {self.session.id}"
        )

class AIQuestionTemplate(models.Model):

    CATEGORY_CHOICES = [
        ("Introduction", "Introduction"),
        ("Experience", "Experience"),
        ("Skills", "Skills"),
        ("Availability", "Availability"),
        ("Salary", "Salary"),
    ]

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES
    )

    question_text = models.TextField()

    question_order = models.PositiveIntegerField(
        default=1
    )

    is_active = models.BooleanField(
        default=True
    )

    jobs = models.ManyToManyField(
        "jobs.Job",
        blank=True,
        related_name="ai_question_templates"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return (
            f"{self.category} - "
            f"{self.question_text[:50]}"
        )

class AIAnswer(models.Model):

    question = models.OneToOneField(
        AIQuestion,
        on_delete=models.CASCADE,
        related_name="answer"
    )

    answer_text = models.TextField(
        blank=True
    )

    transcript = models.TextField(
        blank=True
    )

    answered_at = models.DateTimeField(
        auto_now_add=True
    )

    duration_seconds = models.PositiveIntegerField(
        default=0
    )
    relevance_score = models.FloatField(
        default=0
    )

    completeness_score = models.FloatField(
        default=0
    )

    keyword_score = models.FloatField(
        default=0
    )

    overall_score = models.FloatField(
        default=0
    )

    confidence_score = models.FloatField(
        default=0
    )

    ai_annotations = models.JSONField(
        default=dict,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return (
            f"Answer - "
            f"Question {self.question.question_order}"
        )
class CallLog(models.Model):

    EVENT_CHOICES = [
        ("Triggered", "Triggered"),
        ("Queued", "Queued"),
        ("Started", "Started"),
        ("Completed", "Completed"),
        ("Failed", "Failed"),
        ("Retried", "Retried"),
    ]

    ai_call = models.ForeignKey(
        AICall,
        on_delete=models.CASCADE,
        related_name="logs"
    )

    event = models.CharField(
        max_length=20,
        choices=EVENT_CHOICES
    )

    message = models.TextField(
        blank=True
    )

    triggered_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return (
            f"{self.ai_call.id} - "
            f"{self.event}"
        )

class AvailabilitySlot(models.Model):

    STATUS_CHOICES = [
        ("Available", "Available"),
        ("Booked", "Booked"),
        ("Blocked", "Blocked"),
    ]

    employer = models.ForeignKey(
        "employers.Employer",
        on_delete=models.CASCADE,
        related_name="availability_slots"
    )

    start_time = models.DateTimeField()

    end_time = models.DateTimeField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Available"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return (
            f"{self.employer} - "
            f"{self.start_time} - "
            f"{self.status}"
        )


class InterviewSchedule(models.Model):

    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Confirmed", "Confirmed"),
        ("Rescheduled", "Rescheduled"),
        ("Cancelled", "Cancelled"),
        ("Completed", "Completed"),
    ]

    interview = models.OneToOneField(
        Interview,
        on_delete=models.CASCADE,
        related_name="schedule"
    )

    availability_slot = models.ForeignKey(
        AvailabilitySlot,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="schedules"
    )

    scheduled_start = models.DateTimeField()

    scheduled_end = models.DateTimeField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending"
    )

    confirmation_sent = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return (
            f"Schedule - "
            f"{self.interview.application.id} - "
            f"{self.status}"
        )