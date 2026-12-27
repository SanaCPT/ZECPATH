from interviews.models import AICall

from .eligibility import EligibilityService


class AICallTriggerService:

    @staticmethod
    def trigger(application):

        # Check whether the application is eligible
        if not EligibilityService.is_eligible_for_ai_call(
            application
        ):
            return None

        # Prevent duplicate AI calls
        existing_call = AICall.objects.filter(
            application=application
        ).first()

        if existing_call:
            return existing_call

        # Create a queued AI call
        ai_call = AICall.objects.create(
            application=application,
            status="Queued"
        )

        return ai_call
