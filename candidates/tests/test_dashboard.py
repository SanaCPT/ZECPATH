from django.urls import reverse

from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import User
from candidates.models import Candidates


class CandidateDashboardTestCase(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="dashboard@test.com",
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



    def test_candidate_dashboard(self):

        response = self.client.get(
            reverse(
                "candidate-dashboard"
            )
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        self.assertIn(
            "total_applications",
            response.data
        )


        self.assertIn(
            "applied",
            response.data
        )


        self.assertIn(
            "shortlisted",
            response.data
        )