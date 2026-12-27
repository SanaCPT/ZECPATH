from datetime import date, timedelta

from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from employers.models import Employer
from jobs.models import Job
from admin_panel.models import AuditLog


class AdminPanelAPITestCase(APITestCase):

    def setUp(self):

        self.admin = User.objects.create_user(
            email="admin@test.com",
            password="admin123",
            role="ADMIN",
            is_staff=True
        )

        self.client.force_authenticate(
            user=self.admin
        )

    def create_employer(self):

        employer_user = User.objects.create_user(
            email="employer@test.com",
            password="test123",
            role="EMPLOYER"
        )

        employer = Employer.objects.create(
            user=employer_user,
            company_name="ABC Pvt Ltd",
            location="Calicut",
            industry="IT",
            company_size="50",
            description="Software Company",
            is_verified=False
        )

        return employer

    def create_job(self):

        employer = self.create_employer()

        return Job.objects.create(
            employer=employer,
            title="Python Developer",
            description="Backend Developer",
            skills="Python,Django",
            minimum_ats_score=70,
            location="Calicut",
            salary=50000,
            experience_required=2,
            vacancies=2,
            job_type="Full Time",
            deadline=date.today() + timedelta(days=30),
            is_active=True
        )

    def test_pending_employers(self):

        self.create_employer()

        response = self.client.get(
            "/api/admin/employers/pending/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_approve_employer(self):

        employer = self.create_employer()

        response = self.client.patch(
            f"/api/admin/employers/{employer.id}/approve/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        employer.refresh_from_db()

        self.assertTrue(
            employer.is_verified
        )

    def test_admin_users(self):

        response = self.client.get(
            "/api/admin/users/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_disable_job(self):

        job = self.create_job()

        response = self.client.patch(
            f"/api/admin/jobs/{job.id}/disable/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        job.refresh_from_db()

        self.assertFalse(
            job.is_active
        )

    def test_delete_job(self):

        job = self.create_job()

        response = self.client.delete(
            f"/api/admin/jobs/{job.id}/delete/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_statistics(self):

        response = self.client.get(
            "/api/admin/statistics/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_user_growth(self):

        response = self.client.get(
            "/api/admin/user-growth/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_audit_logs(self):

        AuditLog.objects.create(
            admin=self.admin,
            action="Testing"
        )

        response = self.client.get(
            "/api/admin/audit-logs/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )