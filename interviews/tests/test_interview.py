from datetime import date, timedelta

from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from employers.models import Employer
from candidates.models import Candidates
from jobs.models import Job
from applications.models import Application

from interviews.models import Interview


class InterviewAPITestCase(APITestCase):

    def setUp(self):

        # Employer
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
            is_verified=True
        )

        # Candidate
        self.candidate_user = User.objects.create_user(
            email="candidate@test.com",
            password="test12345",
            role="CANDIDATE"
        )

        # Candidate profile created by signal
        self.candidate = Candidates.objects.get(
            user=self.candidate_user
        )

        self.candidate.phone = "9999999999"
        self.candidate.skills = "Python"
        self.candidate.experience = 2
        self.candidate.education = "BCA"
        self.candidate.save()

        # Job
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

        # Application
        self.application = Application.objects.create(
            candidate=self.candidate,
            job=self.job,
            status="Shortlisted"
        )
    # 1. Employer creates interview

    def test_create_interview(self):
        self.client.force_authenticate(
            user=self.employer_user
        )

        response = self.client.post(
            "/api/interviews/create/",
            {
                "application": self.application.id,
                "interview_date": "2026-08-10T10:00:00+00:00",
                "interview_type": "Online",
                "meeting_link": "https://meet.google.com/test"
            },
            format="json"
        )

        print("STATUS =", response.status_code)
        print("DATA =", response.data)
        print("CONTENT =", response.content)

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )
    # 2. Candidate sees interviews

    def test_candidate_interview_list(self):

        Interview.objects.create(
            application=self.application,
            interview_date=timezone.now(),
            interview_type="Online"
        )

        self.client.force_authenticate(
            user=self.candidate_user
        )

        response = self.client.get(
            "/api/interviews/candidate/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertTrue(
            response.data["success"]
        )

    # 3. Candidate cannot create interview

    def test_candidate_cannot_create_interview(self):

        self.client.force_authenticate(
            user=self.candidate_user
        )

        response = self.client.post(
            "/api/interviews/create/",
            {
                "application": self.application.id,
                "interview_date": "2026-08-10T10:00:00Z"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # 4. Employer cannot create interview
    #    for another employer's job

    def test_wrong_employer_application(self):

        other_user = User.objects.create_user(
            email="other@test.com",
            password="test12345",
            role="EMPLOYER"
        )

        other_employer = Employer.objects.create(
            user=other_user,
            company_name="XYZ Company",
            location="Kochi",
            is_verified=True
        )

        self.client.force_authenticate(
            user=other_user
        )

        response = self.client.post(
            "/api/interviews/create/",
            {
                "application": self.application.id,
                "interview_date": "2026-08-10T10:00:00Z"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    # 5. Interview status default

    def test_default_interview_status(self):

        interview = Interview.objects.create(
            application=self.application,
            interview_date=timezone.now()
        )

        self.assertEqual(
            interview.status,
            "Scheduled"
        )