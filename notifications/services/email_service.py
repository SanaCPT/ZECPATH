from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone

from notifications.models import NotificationLog
from accounts.models import User



def send_application_submitted_email(candidate_email, job_title):

    subject = "Application Submitted Successfully"

    message = (
        f"Your application for {job_title} "
        "has been submitted successfully."
    )

    send_notification(
        candidate_email,
        "APPLICATION_SUBMITTED",
        subject,
        message
    )



def send_shortlisted_email(candidate_email, job_title):

    subject = "Congratulations! You are shortlisted"

    message = (
        f"Congratulations!\n\n"
        f"You have been shortlisted for {job_title}."
    )

    send_notification(
        candidate_email,
        "SHORTLISTED",
        subject,
        message
    )



def send_rejection_email(candidate_email, job_title):

    subject = "Application Update"

    message = (
        f"Thank you for applying for {job_title}.\n\n"
        "We regret to inform you that "
        "your application was not selected."
    )

    send_notification(
        candidate_email,
        "REJECTED",
        subject,
        message
    )



def send_notification(
        candidate_email,
        event,
        subject,
        message
):

    user = User.objects.get(
        email=candidate_email
    )


    log = NotificationLog.objects.create(
        user=user,
        event=event,
        email=candidate_email,
        subject=subject,
        message=message,
        status="PENDING"
    )


    try:

        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [candidate_email],
            fail_silently=False
        )


        log.status = "SENT"
        log.sent_at = timezone.now()
        log.save()


    except Exception as e:

        log.status = "FAILED"
        log.message += f"\nError: {str(e)}"
        log.save()

        raise

def send_interview_confirmation_email(
    email,
    job_title,
    interview_date
):
    subject = "Interview Scheduled"

    message = (
        f"Your interview for {job_title} "
        f"has been scheduled for "
        f"{interview_date}."
    )

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [email],
    )

def send_interview_reminder_email(
    email,
    job_title,
    interview_time,
    reminder_type
):
    subject = f"Interview Reminder - {job_title}"

    message = (
        f"This is a reminder for your "
        f"{job_title} interview.\n\n"
        f"Interview time: {interview_time}\n\n"
        f"Reminder stage: {reminder_type}"
    )

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [email],
        fail_silently=False
    )