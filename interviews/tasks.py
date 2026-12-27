from celery import shared_task

from applications.models import Application
from applications.services.ai_call_trigger import (
    AICallTriggerService
)

from interviews.services.ai_bridge import AIBridgeService

@shared_task
def trigger_ai_call_task(application_id):

    try:
        application = Application.objects.get(
            id=application_id
        )
    except Application.DoesNotExist:
        return "Application not found"

    ai_call = AICallTriggerService.trigger(
        application
    )

    if ai_call is None:
        return "Application is not eligible"

    return f"AI call {ai_call.id} queued"
@shared_task
def retry_failed_ai_call_task(ai_call_id):

    from interviews.models import AICall

    try:
        ai_call = AICall.objects.get(
            id=ai_call_id
        )
    except AICall.DoesNotExist:
        return "AI call not found"

    if ai_call.status != "Failed":
        return "AI call is not failed"

    if ai_call.retry_count >= 3:
        return "Maximum retries reached"

    ai_call.retry_count += 1
    ai_call.status = "Queued"
    ai_call.failure_reason = None
    ai_call.save()

    return f"AI call {ai_call.id} retry queued"

@shared_task
def generate_ai_response_task(prompt):
    service = AIBridgeService()

    try:
        response = service.generate_response(prompt)
        return response

    except ValueError as exc:
        return {
            "success": False,
            "error": str(exc)
        }

    except RuntimeError as exc:
        return {
            "success": False,
            "error": str(exc)
        }