from celery import shared_task
from django.utils import timezone

from .services.email_service import (
    send_application_submitted_email,
    send_shortlisted_email,
    send_rejection_email,
    send_interview_confirmation_email,
    send_interview_reminder_email,
)

from notifications.models import (
    InterviewReminder,
    ReminderDeliveryLog,
)


@shared_task
def send_application_submitted_email_task(
    email,
    job_title
):
    send_application_submitted_email(
        email,
        job_title
    )


@shared_task
def send_shortlisted_email_task(
    email,
    job_title
):
    send_shortlisted_email(
        email,
        job_title
    )


@shared_task
def send_rejection_email_task(
    email,
    job_title
):
    send_rejection_email(
        email,
        job_title
    )


@shared_task
def test_periodic_task():
    print("Periodic Celery task is working!")


@shared_task
def send_interview_confirmation_email_task(
    email,
    job_title,
    interview_date
):
    send_interview_confirmation_email(
        email,
        job_title,
        interview_date
    )


@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=60
)
def send_interview_reminder_task(
    self,
    reminder_id
):

    try:
        reminder = InterviewReminder.objects.select_related(
            "schedule__interview__application__candidate__user",
            "schedule__interview__application__job",
        ).get(
            id=reminder_id
        )

    except InterviewReminder.DoesNotExist:
        return "Reminder not found"

    if reminder.status == "SENT":
        return "Reminder already sent"

    if reminder.attempts >= 3:

        reminder.status = "FAILED"

        reminder.failure_reason = (
            "Maximum reminder attempts reached"
        )

        reminder.save(
            update_fields=[
                "status",
                "failure_reason",
                "updated_at",
            ]
        )

        return "Maximum attempts reached"

    reminder.attempts += 1

    reminder.save(
        update_fields=[
            "attempts",
            "updated_at",
        ]
    )

    try:

        candidate = (
            reminder.schedule
            .interview
            .application
            .candidate
        )

        email = candidate.user.email

        job_title = (
            reminder.schedule
            .interview
            .application
            .job
            .title
        )

        reminder_type = reminder.reminder_type

        # Actually send the email
        send_interview_reminder_email(
            email=email,
            job_title=job_title,
            interview_time=reminder.schedule.scheduled_start,
            reminder_type=reminder_type,
        )

        now = timezone.now()

        # Record successful delivery
        ReminderDeliveryLog.objects.create(
            reminder=reminder,
            attempt_number=reminder.attempts,
            status="SENT",
            sent_at=now,
            failure_reason=None,
        )

        reminder.status = "SENT"
        reminder.sent_at = now
        reminder.failure_reason = None

        reminder.save(
            update_fields=[
                "status",
                "sent_at",
                "failure_reason",
                "updated_at",
            ]
        )

        return "Reminder sent successfully"

    except Exception as exc:

        # Record failed delivery attempt
        ReminderDeliveryLog.objects.create(
            reminder=reminder,
            attempt_number=reminder.attempts,
            status="FAILED",
            sent_at=None,
            failure_reason=str(exc),
        )

        reminder.failure_reason = str(exc)

        reminder.save(
            update_fields=[
                "failure_reason",
                "updated_at",
            ]
        )

        raise self.retry(exc=exc)


@shared_task
def scan_and_send_interview_reminders():

    now = timezone.now()

    reminders = InterviewReminder.objects.filter(
        status="PENDING",
        scheduled_for__lte=now
    )

    count = 0

    for reminder in reminders:

        send_interview_reminder_task.delay(
            reminder.id
        )

        count += 1

    return (
        f"{count} interview reminder(s) queued"
    )