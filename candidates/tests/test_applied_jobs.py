from django.urls import reverse

from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import User
from candidates.models import Candidates

from jobs.models import Job
from employers.models import Employer

from applications.models import Application
from datetime import date, timedelta


class AppliedJobsAPITestCase(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="candidate@test.com",
            password="test12345",
            role="CANDIDATE"
        )


        self.client.force_authenticate(
            user=self.user
        )


        self.candidate = Candidates.objects.get(
            user=self.user
        )


        self.candidate.phone = "9999999999"
        self.candidate.skills = "Python,Django"
        self.candidate.experience = 2
        self.candidate.education = "BCA"

        self.candidate.save()

    def create_application(self):
        employer_user = User.objects.create_user(
            email="employer@test.com",
            password="test12345",
            role="EMPLOYER"
        )

        employer = Employer.objects.create(
            user=employer_user,
            company_name="TATA Technologies",
            description="Software and IT services company",
            website="https://tata.com",
            location="Calicut",
            industry="IT",
            company_domain="Software",
            company_size="1000+",
            is_verified=True
        )

        job = Job.objects.create(
            employer=employer,
            title="Python Developer",
            description="Backend Developer role",
            skills="Python,Django,React",
            location="Calicut",
            salary=50000,
            experience_required=1,
            vacancies=2,
            job_type="Full Time",
            deadline=date.today() + timedelta(days=30),
            is_active=True
        )

        application = Application.objects.create(

            candidate=self.candidate,

            job=job,

            status="Applied"

        )

        return application



    def test_applied_jobs_list(self):

        self.create_application()


        response = self.client.get(
            reverse(
                "applied-jobs"
            )
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        self.assertIn(
            "total_applied_jobs",
            response.data
        )


        self.assertEqual(
            response.data["total_applied_jobs"],
            1
        )


        self.assertIn(
            "applications",
            response.data
        )