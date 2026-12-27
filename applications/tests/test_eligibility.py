from datetime import date, timedelta
from unittest.mock import patch

from django.test import TestCase

from accounts.models import User
from candidates.models import Candidates
from employers.models import Employer
from jobs.models import Job
from applications.models import Application
from applications.services.eligibility import EligibilityService


class EligibilityTestCase(TestCase):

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
            deadline=date.today() + timedelta(days=30),
            is_active=True
        )

        self.application = Application.objects.create(
            candidate=self.candidate,
            job=self.job,
            status="Shortlisted"
        )

    @patch(
        "applications.services.eligibility.ATSScore.objects.get"
    )
    def test_candidate_is_eligible_for_ai_call(
        self,
        mock_ats
    ):

        class DummyATS:
            score = 90

        mock_ats.return_value = DummyATS()

        result = EligibilityService.is_eligible_for_ai_call(
            self.application
        )

        self.assertTrue(result)

    @patch(
        "applications.services.eligibility.ATSScore.objects.get"
    )
    def test_candidate_unavailable(
        self,
        mock_ats
    ):

        class DummyATS:
            score = 90

        mock_ats.return_value = DummyATS()

        self.candidate.is_available_for_call = False
        self.candidate.save()

        result = EligibilityService.is_eligible_for_ai_call(
            self.application
        )

        self.assertFalse(result)

    @patch(
        "applications.services.eligibility.ATSScore.objects.get"
    )
    def test_job_inactive(
        self,
        mock_ats
    ):

        class DummyATS:
            score = 90

        mock_ats.return_value = DummyATS()

        self.job.is_active = False
        self.job.save()

        result = EligibilityService.is_eligible_for_ai_call(
            self.application
        )

        self.assertFalse(result)

    @patch(
        "applications.services.eligibility.ATSScore.objects.get"
    )
    def test_job_deadline_passed(
        self,
        mock_ats
    ):

        class DummyATS:
            score = 90

        mock_ats.return_value = DummyATS()

        self.job.deadline = date.today() - timedelta(days=1)
        self.job.save()

        result = EligibilityService.is_eligible_for_ai_call(
            self.application
        )

        self.assertFalse(result)

    @patch(
        "applications.services.eligibility.ATSScore.objects.get"
    )
    def test_application_not_shortlisted(
        self,
        mock_ats
    ):

        class DummyATS:
            score = 90

        mock_ats.return_value = DummyATS()

        self.application.status = "Applied"
        self.application.save()

        result = EligibilityService.is_eligible_for_ai_call(
            self.application
        )

        self.assertFalse(result)

    @patch(
        "applications.services.eligibility.ATSScore.objects.get"
    )
    def test_ats_score_below_cutoff(
        self,
        mock_ats
    ):

        class DummyATS:
            score = 60

        mock_ats.return_value = DummyATS()

        result = EligibilityService.is_eligible_for_ai_call(
            self.application
        )

        self.assertFalse(result)