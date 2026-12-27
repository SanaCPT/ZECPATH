from notifications.tasks import (
    send_shortlisted_email_task,
    send_rejection_email_task,
)


class NotificationService:

    @staticmethod
    def notify(application):

        candidate_email = application.candidate.user.email

        job_title = application.job.title

        if application.status == "Shortlisted":

            send_shortlisted_email_task.delay(
                candidate_email,
                job_title
            )

        elif application.status == "Rejected":

            send_rejection_email_task.delay(
                candidate_email,
                job_title
            )