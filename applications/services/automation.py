from .eligibility import EligibilityService
from .notification import NotificationService

from applications.models import (
    ApplicationStatusHistory
)


class AutomationService:

    @staticmethod
    def process(application):

        old_status = application.status

        new_status = EligibilityService.get_status(
            application
        )

        if old_status != new_status:
            application.status = new_status
            application.save()

            ApplicationStatusHistory.objects.create(
                application=application,
                old_status=old_status,
                new_status=new_status,
                changed_by=None
            )

            NotificationService.notify(
                application
            )

        return application