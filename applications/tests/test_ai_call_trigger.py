from unittest.mock import patch

from django.test import TestCase

from accounts.models import User
from candidates.models import Candidates
from employers.models import Employer
from jobs.models import Job
from applications.models import Application
from interviews.models import AICall

from applications.services.ai_call_trigger import (
    AICallTriggerService
)


class AICallTriggerTestCase(TestCase):

    def setUp(self):

        candidate_user = User.objects.create_user(
            email="candidate@test.com",
            password="password123",
            role="CANDIDATE"
        )

        self.candidate = candidate_user.candidate_profile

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
            deadline="2026-12-31",
            is_active=True
        )

        self.application = Application.objects.create(
            candidate=self.candidate,
            job=self.job,
            status="Shortlisted"
        )

    @patch(
        "applications.services.ai_call_trigger."
        "EligibilityService.is_eligible_for_ai_call"
    )
    def test_eligible_application_creates_ai_call(
        self,
        mock_eligibility
    ):

        mock_eligibility.return_value = True

        result = AICallTriggerService.trigger(
            self.application
        )

        self.assertIsNotNone(result)

        self.assertEqual(
            result.status,
            "Queued"
        )

        self.assertEqual(
            AICall.objects.count(),
            1
        )

    @patch(
        "applications.services.ai_call_trigger."
        "EligibilityService.is_eligible_for_ai_call"
    )
    def test_ineligible_application_does_not_create_call(
        self,
        mock_eligibility
    ):

        mock_eligibility.return_value = False

        result = AICallTriggerService.trigger(
            self.application
        )

        self.assertIsNone(result)

        self.assertEqual(
            AICall.objects.count(),
            0
        )

    @patch(
        "applications.services.ai_call_trigger."
        "EligibilityService.is_eligible_for_ai_call"
    )
    def test_duplicate_call_is_not_created(
        self,
        mock_eligibility
    ):

        mock_eligibility.return_value = True

        first_call = AICallTriggerService.trigger(
            self.application
        )

        second_call = AICallTriggerService.trigger(
            self.application
        )

        self.assertEqual(
            first_call.id,
            second_call.id
        )

        self.assertEqual(
            AICall.objects.count(),
            1
        )
