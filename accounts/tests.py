from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class AuthAPITests(APITestCase):
    def setUp(self):
        self.register_url = reverse("auth-register")
        self.login_url = reverse("auth-login")

    def test_register_and_login_flow(self):
        payload = {
            "name": "Maya Lin",
            "email": "Maya.Lin@Example.com",
            "password": "StrongPassword!2026",
        }
        reg_res = self.client.post(self.register_url, payload, format="json")
        self.assertEqual(reg_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(reg_res.data["user"]["email"], "maya.lin@example.com")

        login_res = self.client.post(
            self.login_url,
            {"email": "maya.lin@example.com", "password": "StrongPassword!2026"},
            format="json",
        )
        self.assertEqual(login_res.status_code, status.HTTP_200_OK)
        self.assertIn("access", login_res.data)
        self.assertIn("refresh", login_res.data)
        self.assertEqual(login_res.data["user"]["name"], "Maya Lin")

    def test_duplicate_email_rejected(self):
        User.objects.create_user(
            email="dup@example.com",
            name="Existing User",
            password="StrongPassword!2026",
        )
        res = self.client.post(
            self.register_url,
            {"name": "Another", "email": "DUP@example.com", "password": "StrongPassword!2026"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", res.data)

    def test_login_invalid_credentials(self):
        User.objects.create_user(
            email="user@example.com",
            name="Test User",
            password="StrongPassword!2026",
        )
        res = self.client.post(
            self.login_url,
            {"email": "user@example.com", "password": "WrongPassword!"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn("error", res.data)
