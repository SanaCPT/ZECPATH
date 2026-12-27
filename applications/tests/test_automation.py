from django.test import TestCase
from unittest.mock import patch

from accounts.models import User
from candidates.models import Candidates
from employers.models import Employer
from jobs.models import Job

from applications.models import (
    Application,
    ATSScore,
    ApplicationStatusHistory
)

from applications.services.automation import (
    AutomationService
)


class AutomationTestCase(TestCase):


    def setUp(self):

        self.candidate_user = User.objects.create_user(
            email="candidate@test.com",
            password="password123",
            role="CANDIDATE"
        )


        self.candidate = self.candidate_user.candidate_profile


        employer_user = User.objects.create_user(
            email="employer@test.com",
            password="password123",
            role="EMPLOYER"
        )


        employer = Employer.objects.create(
            user=employer_user,
            company_name="Google",
            location="Bangalore",
            is_verified=True
        )


        self.job = Job.objects.create(
            employer=employer,
            title="Backend Developer",
            description="Django Developer",
            skills="Python,Django",
            minimum_ats_score=70,
            location="Remote",
            salary=50000,
            experience_required=1,
            vacancies=1,
            job_type="Full Time",
            deadline="2026-12-31"
        )


        self.application = Application.objects.create(
            candidate=self.candidate,
            job=self.job,
            status="Applied"
        )



    @patch(
        "applications.services.automation.NotificationService.notify"
    )
    @patch(
        "applications.services.automation.EligibilityService.get_status"
    )
    def test_application_shortlisted(
        self,
        mock_status,
        mock_notification
    ):

        mock_status.return_value = "Shortlisted"


        result = AutomationService.process(
            self.application
        )


        self.assertEqual(
            result.status,
            "Shortlisted"
        )


        mock_notification.assert_called_once()


        self.assertEqual(
            ApplicationStatusHistory.objects.count(),
            1
        )