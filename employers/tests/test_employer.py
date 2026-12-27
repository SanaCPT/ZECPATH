from datetime import date, timedelta

from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from employers.models import Employer
from jobs.models import Job
from applications.models import Application
from candidates.models import Candidates


class EmployerAPITestCase(APITestCase):

    def setUp(self):

        # Create verified employer user
        self.employer_user = User.objects.create_user(
            email="employer@test.com",
            password="test12345",
            role="EMPLOYER"
        )

        self.employer = Employer.objects.create(
            user=self.employer_user,
            company_name="ABC Technologies",
            location="Calicut",
            industry="IT",
            company_size="50",
            description="Software Company",
            is_verified=True
        )


        self.client.force_authenticate(
            user=self.employer_user
        )


        self.job = Job.objects.create(
            employer=self.employer,
            title="Python Developer",
            description="Backend Developer",
            skills="Python,Django",
            location="Calicut",
            salary=50000,
            experience_required=2,
            vacancies=2,
            job_type="Full Time",
            deadline=date.today() + timedelta(days=30),
            is_active=True
        )


    # 1. Get Employer Profile

    def test_get_profile(self):

        response = self.client.get(
            "/api/employer/profile/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


    # 2. Update Employer Profile

    def test_update_profile(self):

        response = self.client.put(
            "/api/employer/profile/",
            {
                "company_name": "Updated Technologies",
                "location": "Bangalore"
            },
            format="json"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        self.employer.refresh_from_db()

        self.assertEqual(
            self.employer.company_name,
            "Updated Technologies"
        )


    # 3. Delete Employer Profile

    def test_delete_profile(self):

        response = self.client.delete(
            "/api/employer/profile/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        self.employer.refresh_from_db()

        self.assertTrue(
            self.employer.is_deleted
        )


    # 4. Employer Job List

    def test_job_list(self):

        response = self.client.get(
            "/api/employer/jobs/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        self.assertTrue(
            response.data["success"]
        )


    # 5. Close Job

    def test_close_job(self):

        response = self.client.patch(
            f"/api/employer/jobs/{self.job.id}/close/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        self.job.refresh_from_db()


        self.assertFalse(
            self.job.is_active
        )


    # 6. Employer Dashboard Analytics

    def test_dashboard_analytics(self):

        response = self.client.get(
            "/api/employer/dashboard/analytics/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        self.assertTrue(
            response.data["success"]
        )


    # 7. Employer Applications List

    def test_applications_list(self):

        candidate_user = User.objects.create_user(
            email="candidate@test.com",
            password="test12345",
            role="CANDIDATE"
        )


        # Candidate profile is auto-created by signal
        candidate = Candidates.objects.get(
            user=candidate_user
        )


        candidate.phone = "9999999999"
        candidate.skills = "Python"
        candidate.experience = 2
        candidate.education = "BCA"
        candidate.save()


        Application.objects.create(
            candidate=candidate,
            job=self.job
        )


        response = self.client.get(
            reverse(
                "employer-applications",
                args=[self.job.id]
            )
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


    # 8. Candidate cannot access employer APIs

    def test_candidate_cannot_access_employer_jobs(self):

        candidate_user = User.objects.create_user(
            email="candidate2@test.com",
            password="test12345",
            role="CANDIDATE"
        )


        self.client.force_authenticate(
            user=candidate_user
        )


        response = self.client.get(
            "/api/employer/jobs/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )