from django.test import TestCase
from unittest.mock import patch


from applications.services.notification import (
    NotificationService
)



class NotificationServiceTest(TestCase):


    @patch(
        "applications.services.notification.send_shortlisted_email_task.delay"
    )
    def test_shortlisted_email(
        self,
        mock_email
    ):


        application = type(
            "Application",
            (),
            {

                "status":"Shortlisted",

                "candidate":type(
                    "Candidate",
                    (),
                    {
                        "user":type(
                            "User",
                            (),
                            {
                                "email":
                                "candidate@test.com"
                            }
                        )()
                    }
                )(),

                "job":type(
                    "Job",
                    (),
                    {
                        "title":
                        "Python Developer"
                    }
                )()

            }
        )()


        NotificationService.notify(
            application
        )


        mock_email.assert_called_once()