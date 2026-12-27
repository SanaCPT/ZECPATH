from unittest.mock import patch

from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import User
from employers.models import Employer
from candidates.models import Candidates

from jobs.models import Job

from applications.models import (
    Application,
    ApplicationStatusHistory
)

from resume_parser.models import Resume


class ApplicationAPITestCase(APITestCase):


    def setUp(self):

        # -------------------------
        # Candidate
        # -------------------------

        self.candidate_user = User.objects.create_user(
            email="candidate@test.com",
            password="password123",
            role="CANDIDATE"
        )


        # Signal creates candidate profile
        self.candidate = self.candidate_user.candidate_profile


        # Candidate Resume for ATS
        self.resume = Resume.objects.create(
            candidate=self.candidate_user,
            file="resumes/test_resume.pdf",
            extracted_data={
                "skills": [
                    "Python",
                    "Django"
                ],
                "experience_years": 1,
                "education": "BCA"
            }
        )



        # -------------------------
        # Employer
        # -------------------------

        self.employer_user = User.objects.create_user(
            email="employer@test.com",
            password="password123",
            role="EMPLOYER"
        )


        self.employer = Employer.objects.create(
            user=self.employer_user,
            company_name="Test Company",
            location="Kochi",
            is_verified=True
        )



        # -------------------------
        # Job
        # -------------------------

        self.job = Job.objects.create(
            employer=self.employer,
            title="Python Developer",
            description="Looking for Django Developer",
            skills="Python,Django",
            minimum_ats_score=70,
            location="Kochi",
            salary=50000,
            experience_required=0,
            vacancies=2,
            job_type="Full Time",
            deadline="2026-12-31"
        )



    # ---------------------------------
    # Candidate apply job
    # ---------------------------------

    @patch(
        "applications.views.send_application_submitted_email_task.delay"
    )
    def test_candidate_can_apply_job(
        self,
        mock_email
    ):

        self.client.force_authenticate(
            user=self.candidate_user
        )


        response = self.client.post(
            f"/api/applications/jobs/{self.job.id}/apply/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )


        self.assertEqual(
            Application.objects.count(),
            1
        )


        mock_email.assert_called_once()



    # ---------------------------------
    # Candidate application list
    # ---------------------------------

    def test_candidate_application_list(self):

        Application.objects.create(
            candidate=self.candidate,
            job=self.job
        )


        self.client.force_authenticate(
            user=self.candidate_user
        )


        response = self.client.get(
            "/api/applications/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        self.assertEqual(
            response.data["count"],
            1
        )



    # ---------------------------------
    # Duplicate apply prevention
    # ---------------------------------

    def test_candidate_cannot_apply_twice(self):

        Application.objects.create(
            candidate=self.candidate,
            job=self.job
        )


        self.client.force_authenticate(
            user=self.candidate_user
        )


        response = self.client.post(
            f"/api/applications/jobs/{self.job.id}/apply/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )



    # ---------------------------------
    # Employer application list
    # ---------------------------------

    def test_employer_can_view_applications(self):

        Application.objects.create(
            candidate=self.candidate,
            job=self.job
        )


        self.client.force_authenticate(
            user=self.employer_user
        )


        response = self.client.get(
            "/api/applications/employer/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        self.assertEqual(
            response.data["count"],
            1
        )



    # ---------------------------------
    # Employer update status
    # ---------------------------------

    def test_employer_update_application_status(self):

        application = Application.objects.create(
            candidate=self.candidate,
            job=self.job
        )


        self.client.force_authenticate(
            user=self.employer_user
        )


        response = self.client.patch(
            f"/api/applications/{application.id}/status/",
            {
                "status": "Shortlisted"
            },
            format="json"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        application.refresh_from_db()


        self.assertEqual(
            application.status,
            "Shortlisted"
        )


        self.assertEqual(
            ApplicationStatusHistory.objects.count(),
            1
        )



    # ---------------------------------
    # Application history
    # ---------------------------------

    def test_application_history(self):

        application = Application.objects.create(
            candidate=self.candidate,
            job=self.job
        )


        ApplicationStatusHistory.objects.create(
            application=application,
            old_status="Applied",
            new_status="Shortlisted",
            changed_by=self.employer_user
        )


        self.client.force_authenticate(
            user=self.candidate_user
        )


        response = self.client.get(
            f"/api/applications/{application.id}/history/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        self.assertEqual(
            len(response.data["history"]),
            1
        )