from django.utils import timezone

from applications.models import ATSScore


class EligibilityService:

    @staticmethod
    def get_status(application):

        ats = ATSScore.objects.get(
            application=application
        )

        cutoff = application.job.minimum_ats_score

        if ats.score >= cutoff:
            return "Shortlisted"

        return "Rejected"

    @staticmethod
    def is_eligible_for_ai_call(application):

        # Rule 1: Candidate must be available
        if not application.candidate.is_available_for_call:
            return False

        # Rule 2: Job must be active
        if not application.job.is_active:
            return False

        # Rule 3: Job deadline must not have passed
        today = timezone.localdate()

        if application.job.deadline < today:
            return False

        # Rule 4: Application must be shortlisted
        if application.status != "Shortlisted":
            return False

        # Rule 5: ATS score must meet the job requirement
        try:
            ats = ATSScore.objects.get(
                application=application
            )
        except ATSScore.DoesNotExist:
            return False

        if ats.score < application.job.minimum_ats_score:
            return False

        return True