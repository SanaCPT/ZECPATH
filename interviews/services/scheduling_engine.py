from django.db import transaction
from django.utils import timezone

from interviews.models import (
    InterviewSchedule,
    AvailabilitySlot,
)

from notifications.tasks import (
    send_interview_confirmation_email_task,
)


class InterviewSchedulingService:

    @staticmethod
    def validate_slot(slot):
        if slot.status != "Available":
            raise ValueError(
                "Availability slot is not available"
            )

        if slot.start_time >= slot.end_time:
            raise ValueError(
                "Slot start time must be before end time"
            )

        if slot.end_time <= timezone.now():
            raise ValueError(
                "Availability slot is in the past"
            )

        return True

    @staticmethod
    def check_conflict(
        employer,
        start_time,
        end_time
    ):
        return InterviewSchedule.objects.filter(
            interview__application__job__employer=employer,
            scheduled_start__lt=end_time,
            scheduled_end__gt=start_time,
            status__in=[
                "Pending",
                "Confirmed",
                "Rescheduled",
            ],
        ).exists()

    @classmethod
    @transaction.atomic
    def schedule_interview(
        cls,
        interview,
        slot
    ):
        cls.validate_slot(slot)

        employer = (
            interview.application.job.employer
        )

        if cls.check_conflict(
            employer,
            slot.start_time,
            slot.end_time
        ):
            raise ValueError(
                "Employer already has an interview "
                "scheduled during this time"
            )

        if InterviewSchedule.objects.filter(
            interview=interview
        ).exists():
            raise ValueError(
                "Interview already has a schedule"
            )

        schedule = InterviewSchedule.objects.create(
            interview=interview,
            availability_slot=slot,
            scheduled_start=slot.start_time,
            scheduled_end=slot.end_time,
            status="Confirmed",
        )

        slot.status = "Booked"

        slot.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        interview.interview_date = (
            slot.start_time
        )

        interview.status = "Scheduled"

        interview.save(
            update_fields=[
                "interview_date",
                "status",
            ]
        )

        candidate_email = (
            interview.application.candidate.user.email
        )

        job_title = (
            interview.application.job.title
        )

        send_interview_confirmation_email_task.delay(
            candidate_email,
            job_title,
            schedule.scheduled_start.isoformat()
        )

        schedule.confirmation_sent = True

        schedule.save(
            update_fields=[
                "confirmation_sent",
                "updated_at",
            ]
        )

        return schedule

    @staticmethod
    def cancel_schedule(schedule):

        schedule.status = "Cancelled"

        schedule.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        slot = schedule.availability_slot

        if slot:
            slot.status = "Available"

            slot.save(
                update_fields=[
                    "status",
                    "updated_at",
                ]
            )

        return