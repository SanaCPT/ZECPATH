from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from notifications.models import NotificationLog


class NotificationAPITestCase(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="candidate@test.com",
            password="test12345",
            role="CANDIDATE"
        )


        self.client.force_authenticate(
            user=self.user
        )


        self.notification = NotificationLog.objects.create(
            user=self.user,
            event="APPLICATION_SUBMITTED",
            email="candidate@test.com",
            subject="Application Submitted",
            message="Your application was submitted successfully.",
            status="PENDING"
        )


    # 1. Notification list

    def test_notification_list(self):

        response = self.client.get(
            "/api/notifications/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


        self.assertTrue(
            response.data["success"]
        )


        self.assertEqual(
            response.data["count"],
            1
        )


    # 2. Notification data validation

    def test_notification_data(self):

        response = self.client.get(
            "/api/notifications/"
        )


        notification = response.data["notifications"][0]


        self.assertEqual(
            notification["event"],
            "APPLICATION_SUBMITTED"
        )


        self.assertEqual(
            notification["status"],
            "PENDING"
        )


    # 3. Multiple notifications

    def test_multiple_notifications(self):

        NotificationLog.objects.create(
            user=self.user,
            event="SHORTLISTED",
            email="candidate@test.com",
            subject="Shortlisted",
            message="You are shortlisted.",
            status="PENDING"
        )


        response = self.client.get(
            "/api/notifications/"
        )


        self.assertEqual(
            response.data["count"],
            2
        )


    # 4. Authentication required

    def test_notification_requires_authentication(self):

        self.client.force_authenticate(
            user=None
        )


        response = self.client.get(
            "/api/notifications/"
        )


        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


    # 5. Notification ordering

    def test_notification_ordering(self):

        second = NotificationLog.objects.create(
            user=self.user,
            event="REJECTED",
            email="candidate@test.com",
            subject="Rejected",
            message="Application rejected.",
            status="PENDING"
        )


        response = self.client.get(
            "/api/notifications/"
        )


        first_id = response.data["notifications"][0]["id"]


        self.assertEqual(
            first_id,
            second.id
        )