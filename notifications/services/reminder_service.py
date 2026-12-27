from datetime import timedelta

from django.utils import timezone

from notifications.models import InterviewReminder


class InterviewReminderService:

    REMINDER_RULES = [
        ("24_HOURS", timedelta(hours=24)),
        ("1_HOUR", timedelta(hours=1)),
        ("15_MINUTES", timedelta(minutes=15)),
    ]

    @classmethod
    def create_reminders(cls, schedule):
        """
        Create reminder records for a confirmed interview.
        """

        if schedule.status != "Confirmed":
            raise ValueError(
                "Reminders can only be created "
                "for confirmed schedules."
            )

        interview_time = schedule.scheduled_start

        if interview_time <= timezone.now():
            raise ValueError(
                "Interview time must be in the future."
            )

        created_reminders = []

        for reminder_type, offset in cls.REMINDER_RULES:

            scheduled_for = interview_time - offset

            reminder, created = (
                InterviewReminder.objects.get_or_create(
                    schedule=schedule,
                    reminder_type=reminder_type,
                    defaults={
                        "scheduled_for": scheduled_for,
                        "status": "PENDING",
                    },
                )
            )

            if created:
                created_reminders.append(reminder)

        return created_reminders


