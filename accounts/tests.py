from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class LandingNavbarTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.organizer = User.objects.create_user(
            username="nav-organizer@example.com",
            email="nav-organizer@example.com",
            password="pass12345",
            first_name="Dana",
            last_name="Organizer",
            role="organizer",
        )
        self.attendee = User.objects.create_user(
            username="nav-attendee@example.com",
            email="nav-attendee@example.com",
            password="pass12345",
            first_name="Ari",
            last_name="Attendee",
            role="attendee",
        )

    def test_anonymous_landing_nav_has_login_and_create_event_next_link(self):
        response = self.client.get(reverse("landing"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Log in")
        self.assertContains(response, f"{reverse('accounts:login')}?next={reverse('events:event_create')}")
        self.assertNotContains(response, "Browse Events")

    def test_organizer_landing_nav_shows_user_dropdown_and_create_event(self):
        self.client.login(username="nav-organizer@example.com", password="pass12345")

        response = self.client.get(reverse("landing"))

        self.assertContains(response, "Dana Organizer")
        self.assertContains(response, "Log out")
        self.assertContains(response, reverse("events:event_create"))
        self.assertNotContains(response, "Log in")

    def test_attendee_landing_nav_shows_user_dropdown_and_find_events(self):
        self.client.login(username="nav-attendee@example.com", password="pass12345")

        response = self.client.get(reverse("landing"))

        self.assertContains(response, "Ari Attendee")
        self.assertContains(response, "Log out")
        self.assertContains(response, "Find Events")
        self.assertNotContains(response, "Log in")
