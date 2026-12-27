from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import User
from employers.models import Employer
from jobs.models import Job


class JobAPITestCase(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="employer@test.com",
            password="password123",
            role="EMPLOYER"
        )

        self.employer = Employer.objects.create(
            user=self.user,
            company_name="Test Company",
            location="Kochi",
            is_verified=True
        )

        self.client.force_authenticate(
            user=self.user
        )


    def create_job(self):

        return Job.objects.create(
            employer=self.employer,
            title="Python Developer",
            description="Django Developer",
            skills="Python,Django",
            minimum_ats_score=70,
            location="Kochi",
            salary=50000,
            experience_required=0,
            vacancies=2,
            job_type="Full Time",
            deadline="2026-12-31"
        )


    def test_employer_can_create_job(self):

        data = {
            "title": "Python Developer",
            "description": "Looking for Django Developer",
            "skills": "Python,Django",
            "minimum_ats_score": 70,
            "location": "Kochi",
            "salary": "50000",
            "experience_required": 0,
            "vacancies": 2,
            "job_type": "Full Time",
            "deadline": "2026-12-31",
            "is_active": True
        }


        response = self.client.post(
            "/api/jobs/create/",
            data,
            format="json"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )


        self.assertEqual(
            Job.objects.count(),
            1
        )


    def test_latest_jobs(self):

        self.create_job()


        response = self.client.get(
            "/api/jobs/latest/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        self.assertEqual(
            len(response.data),
            1
        )



    def test_featured_jobs(self):

        Job.objects.create(
            employer=self.employer,
            title="AI Engineer",
            description="Machine Learning Developer",
            skills="Python,AI,Machine Learning",
            minimum_ats_score=90,
            location="Kochi",
            salary=70000,
            experience_required=2,
            vacancies=1,
            job_type="Full Time",
            deadline="2026-12-31"
        )


        response = self.client.get(
            "/api/jobs/featured/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        self.assertEqual(
            len(response.data),
            1
        )


        self.assertEqual(
            response.data[0]["title"],
            "AI Engineer"
        )



    def test_unauthenticated_user_cannot_create_job(self):

        self.client.force_authenticate(
            user=None
        )


        response = self.client.post(
            "/api/jobs/create/",
            {},
            format="json"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )



    def test_candidate_cannot_create_job(self):

        candidate = User.objects.create_user(
            email="candidate@test.com",
            password="password123",
            role="CANDIDATE"
        )


        self.client.force_authenticate(
            user=candidate
        )


        response = self.client.post(
            "/api/jobs/create/",
            {},
            format="json"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )



    def test_unverified_employer_cannot_create_job(self):

        user = User.objects.create_user(
            email="unverified@test.com",
            password="password123",
            role="EMPLOYER"
        )


        Employer.objects.create(
            user=user,
            company_name="Unverified Company",
            location="Kochi",
            is_verified=False
        )


        self.client.force_authenticate(
            user=user
        )


        response = self.client.post(
            "/api/jobs/create/",
            {},
            format="json"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )



    def test_employer_can_update_own_job(self):

        job = self.create_job()


        response = self.client.put(
            f"/api/jobs/{job.id}/update/",
            {
                "title": "Senior Python Developer"
            },
            format="json"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        job.refresh_from_db()


        self.assertEqual(
            job.title,
            "Senior Python Developer"
        )



    def test_employer_cannot_update_other_employer_job(self):

        another_user = User.objects.create_user(
            email="another@test.com",
            password="password123",
            role="EMPLOYER"
        )


        Employer.objects.create(
            user=another_user,
            company_name="Another Company",
            location="Kochi",
            is_verified=True
        )


        job = self.create_job()


        self.client.force_authenticate(
            user=another_user
        )


        response = self.client.put(
            f"/api/jobs/{job.id}/update/",
            {
                "title": "Hacked Title"
            },
            format="json"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )



    def test_job_list(self):

        self.create_job()


        response = self.client.get(
            "/api/jobs/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        self.assertEqual(
            len(response.data),
            1
        )



    def test_employer_can_close_job(self):

        job = self.create_job()


        response = self.client.patch(
            f"/api/jobs/{job.id}/close/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        job.refresh_from_db()


        self.assertFalse(
            job.is_active
        )