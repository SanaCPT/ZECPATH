from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import User
from candidates.models import Candidates
from employers.models import Employer
from jobs.models import Job, SavedJob



class SavedJobTestCase(APITestCase):

    def setUp(self):
        # Candidate
        self.candidate_user = User.objects.create_user(
            email="candidate@test.com",
            password="password123",
            role="CANDIDATE"
        )

        self.candidate = self.candidate_user.candidate_profile

        # Employer
        self.employer_user = User.objects.create_user(
            email="emp@test.com",
            password="password",
            role="EMPLOYER"
        )

        self.employer = Employer.objects.create(
            user=self.employer_user,
            company_name="Google",
            location="Bangalore",
            is_verified=True
        )

        # Job
        self.job = Job.objects.create(
            employer=self.employer,
            title="Backend Developer",
            description="Django",
            skills="Python,Django",
            minimum_ats_score=70,
            location="Remote",
            salary=50000,
            experience_required=1,
            vacancies=2,
            job_type="Full Time",
            deadline="2026-12-31"
        )

        self.client.force_authenticate(
            user=self.candidate_user
        )

    def test_candidate_can_save_job(self):


        response = self.client.post(
            f"/api/jobs/{self.job.id}/save/"
        )


        self.assertEqual(
            response.status_code,
            201
        )


        self.assertEqual(
            SavedJob.objects.count(),
            1
        )


    def test_duplicate_saved_job_not_allowed(self):


        SavedJob.objects.create(
            candidate=self.candidate,
            job=self.job
        )


        response = self.client.post(
            f"/api/jobs/{self.job.id}/save/"
        )


        self.assertEqual(
            response.status_code,
            400
        )