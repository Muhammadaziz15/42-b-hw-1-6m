from django.test import TestCase
from django.contrib import admin
from django.urls import reverse
from apps.testapp.admin import CustomUserAdmin
from apps.testapp.models import CustomUser


class CustomUserTests(TestCase):
    def test_regular_user_defaults_to_client_with_optional_profile_fields(self):
        user = CustomUser.objects.create_user(
            email="client@example.com",
            password="secure-test-password",
        )

        self.assertEqual(user.role, CustomUser.Role.CLIENT)
        self.assertEqual(user.bio, "")
        self.assertIsNone(user.birth_date)
        self.assertFalse(user.is_verified)

    def test_superuser_can_be_created_with_email_and_password(self):
        user = CustomUser.objects.create_superuser(
            email="admin@example.com",
            password="secure-test-password",
        )

        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertEqual(user.role, CustomUser.Role.ADMIN)

    def test_custom_user_admin_exposes_profile_and_verification_fields(self):
        user_admin = admin.site._registry[CustomUser]

        self.assertIsInstance(user_admin, CustomUserAdmin)
        self.assertEqual(
            user_admin.list_display,
            ("email", "role", "is_verified", "is_active"),
        )
        self.assertEqual(user_admin.list_filter, ("role", "is_verified"))
        self.assertEqual(user_admin.search_fields, ("email", "username"))
        self.assertIn("bio", user_admin.fieldsets[1][1]["fields"])
        self.assertIn("birth_date", user_admin.fieldsets[1][1]["fields"])
        self.assertIn("is_verified", user_admin.fieldsets[2][1]["fields"])

    def test_admin_can_create_regular_client_user(self):
        admin_user = CustomUser.objects.create_superuser(
            email="admin@example.com",
            password="secure-test-password",
        )
        self.client.force_login(admin_user)

        response = self.client.post(
            reverse("admin:testapp_customuser_add"),
            {
                "email": "new-client@example.com",
                "password1": "secure-test-password",
                "password2": "secure-test-password",
                "role": CustomUser.Role.CLIENT,
                "is_active": "on",
            },
        )

        self.assertEqual(response.status_code, 302)
        user = CustomUser.objects.get(email="new-client@example.com")
        self.assertEqual(user.role, CustomUser.Role.CLIENT)
