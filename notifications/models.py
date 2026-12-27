from django.db import models
from django.conf import settings


class NotificationLog(models.Model):

    EVENT_CHOICES = [
        ("APPLICATION_SUBMITTED", "Application Submitted"),
        ("SHORTLISTED", "Shortlisted"),
        ("REJECTED", "Rejected"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    event = models.CharField(
        max_length=50,
        choices=EVENT_CHOICES
    )

    email = models.EmailField()

    subject = models.CharField(
        max_length=255
    )

    message = models.TextField()

    status = models.CharField(
        max_length=20,
        default="PENDING"
    )

    sent_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )


    def __str__(self):
        return f"{self.email} - {self.event}"
class InterviewReminder(models.Model):

    REMINDER_TYPE_CHOICES = [
        ("24_HOURS", "24 Hours Before"),
        ("1_HOUR", "1 Hour Before"),
        ("15_MINUTES", "15 Minutes Before"),
    ]

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("SENT", "Sent"),
        ("FAILED", "Failed"),
    ]

    schedule = models.ForeignKey(
        "interviews.InterviewSchedule",
        on_delete=models.CASCADE,
        related_name="reminders"
    )

    reminder_type = models.CharField(
        max_length=30,
        choices=REMINDER_TYPE_CHOICES
    )

    scheduled_for = models.DateTimeField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="PENDING"
    )

    attempts = models.PositiveIntegerField(
        default=0
    )

    sent_at = models.DateTimeField(
        null=True,
        blank=True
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
            f"{self.schedule.interview.application.id} - "
            f"{self.reminder_type} - "
            f"{self.status}"
        )

class ReminderDeliveryLog(models.Model):

    STATUS_CHOICES = [
        ("SENT", "Sent"),
        ("FAILED", "Failed"),
    ]

    reminder = models.ForeignKey(
        InterviewReminder,
        on_delete=models.CASCADE,
        related_name="delivery_logs"
    )

    attempt_number = models.PositiveIntegerField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES
    )

    failure_reason = models.TextField(
        blank=True,
        null=True
    )

    sent_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return (
            f"{self.reminder.id} - "
            f"Attempt {self.attempt_number} - "
            f"{self.status}"
        )