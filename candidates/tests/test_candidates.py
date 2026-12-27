from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile

from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import User
from candidates.models import Candidates


class CandidateAPITestCase(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="candidate@test.com",
            password="test12345",
            role="CANDIDATE"
        )

        self.client.force_authenticate(
            user=self.user
        )


        self.profile_data = {

            "phone": "9999999999",

            "skills": "Python,Django,React",

            "experience": 2,

            "education": "BCA",

            "linkedin": "https://linkedin.com/test",

            "expected_salary": 50000,

            "city": "Calicut",

            "country": "India"

        }



    def create_candidate(self):

        candidate, created = Candidates.objects.get_or_create(
            user=self.user,
            defaults=self.profile_data
        )


        if not created:

            for key,value in self.profile_data.items():

                setattr(
                    candidate,
                    key,
                    value
                )

            candidate.save()


        return candidate

    def test_create_candidate_profile(self):

            user = User.objects.create_user(
                email="newcandidate@test.com",
                password="test12345",
                role="USER"
            )

            self.client.force_authenticate(
                user=user
            )

            response = self.client.post(
                reverse("candidate-profile"),
                self.profile_data,
                format="json"
            )

            self.assertEqual(
                response.status_code,
                status.HTTP_201_CREATED
            )


    def test_duplicate_candidate_profile(self):

        self.create_candidate()


        response = self.client.post(
            reverse("candidate-profile"),
            self.profile_data,
            format="json"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )



    def test_get_candidate_profile(self):

        self.create_candidate()


        response = self.client.get(
            reverse("candidate-profile")
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )



    def test_update_candidate_profile(self):

        self.create_candidate()


        response = self.client.put(
            reverse("candidate-profile"),
            {
                "city":"Bangalore"
            },
            format="json"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        self.assertEqual(
            response.data["city"],
            "Bangalore"
        )



    def test_delete_candidate_profile(self):

        self.create_candidate()


        response = self.client.delete(
            reverse("candidate-profile")
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )



    def test_resume_upload(self):

        self.create_candidate()


        file = SimpleUploadedFile(
            "resume.pdf",
            b"dummy pdf content",
            content_type="application/pdf"
        )


        response = self.client.post(
            reverse("resume-upload"),
            {
                "resume":file
            },
            format="multipart"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )



    def test_candidate_list(self):

        self.create_candidate()


        response = self.client.get(
            reverse("candidate-list")
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )