from django.core.files.uploadedfile import SimpleUploadedFile

from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import User
from resume_parser.models import Resume

from unittest.mock import patch



class ResumeParserTestCase(APITestCase):


    def setUp(self):

        self.user = User.objects.create_user(
            email="candidate@test.com",
            password="password123",
            role="CANDIDATE"
        )

        self.client.force_authenticate(
            user=self.user
        )



    @patch(
        "resume_parser.views.extract_resume_text"
    )
    @patch(
        "resume_parser.views.clean_text"
    )
    @patch(
        "resume_parser.views.analyze_resume"
    )
    def test_resume_upload(
        self,
        mock_analyze,
        mock_clean,
        mock_extract
    ):


        mock_extract.return_value = (
            "Python Django Developer"
        )


        mock_clean.return_value = (
            "python django developer"
        )


        mock_analyze.return_value = {

            "skills": [
                "Python",
                "Django"
            ]

        }


        file = SimpleUploadedFile(
            "resume.pdf",
            b"dummy pdf content",
            content_type="application/pdf"
        )


        response = self.client.post(
            "/api/resume/upload/",
            {
                "resume": file
            },
            format="multipart"
        )


        self.assertEqual(
            response.status_code,
            200
        )


        self.assertEqual(
            Resume.objects.count(),
            1
        )


        resume = Resume.objects.first()


        self.assertEqual(
            resume.extracted_data["skills"],
            [
                "Python",
                "Django"
            ]
        )



    def test_resume_upload_without_file(self):


        response = self.client.post(
            "/api/resume/upload/",
            {}
        )


        self.assertEqual(
            response.status_code,
            400
        )



    def test_resume_upload_requires_login(self):


        self.client.force_authenticate(
            user=None
        )


        file = SimpleUploadedFile(
            "resume.pdf",
            b"dummy",
            content_type="application/pdf"
        )


        response = self.client.post(
            "/api/resume/upload/",
            {
                "resume": file
            },
            format="multipart"
        )


        self.assertEqual(
            response.status_code,
            401
        )