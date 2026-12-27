from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import User


class AuthTestCase(APITestCase):

    def test_user_signup(self):

        data = {
            "email": "test@gmail.com",
            "phone": "9999999999",
            "role": "CANDIDATE",
            "password": "testpassword123"
        }

        response = self.client.post(
            "/api/accounts/signup/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )


    def test_login(self):

        user = User.objects.create_user(
            email="login@gmail.com",
            password="password123",
            role="CANDIDATE"
        )

        response = self.client.post(
            "/api/accounts/login/",
            {
                "email": "login@gmail.com",
                "password": "password123"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn(
            "access",
            response.data
        )