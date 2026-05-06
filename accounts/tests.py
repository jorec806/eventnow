from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from events.models import Event
from registrations.models import Registration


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

    def test_landing_featured_events_come_from_published_events_by_attendee_count(self):
        User = get_user_model()
        organizer = User.objects.create_user(
            username="featured-organizer@example.com",
            email="featured-organizer@example.com",
            password="pass12345",
            role="organizer",
        )
        attendees = [
            User.objects.create_user(
                username=f"featured-attendee-{index}@example.com",
                email=f"featured-attendee-{index}@example.com",
                password="pass12345",
                role="attendee",
            )
            for index in range(1, 7)
        ]

        popular_event = Event.objects.create(
            organizer=organizer,
            title="Popular Event",
            event_date=date(2026, 6, 1),
            is_published=True,
        )
        second_event = Event.objects.create(
            organizer=organizer,
            title="Second Event",
            event_date=date(2026, 6, 2),
            is_published=True,
        )
        third_event = Event.objects.create(
            organizer=organizer,
            title="Third Event",
            event_date=date(2026, 6, 3),
            is_published=True,
        )
        quiet_event = Event.objects.create(
            organizer=organizer,
            title="Quiet Event",
            event_date=date(2026, 6, 4),
            is_published=True,
        )
        draft_event = Event.objects.create(
            organizer=organizer,
            title="Draft Event",
            event_date=date(2026, 6, 5),
            is_published=False,
        )

        for attendee in attendees[:3]:
            Registration.objects.create(event=popular_event, attendee=attendee)
        for attendee in attendees[:2]:
            Registration.objects.create(event=second_event, attendee=attendee)
        Registration.objects.create(event=third_event, attendee=attendees[0])

        response = self.client.get(reverse("landing"))

        self.assertContains(response, popular_event.title)
        self.assertContains(response, second_event.title)
        self.assertContains(response, third_event.title)
        self.assertNotContains(response, quiet_event.title)
        self.assertNotContains(response, draft_event.title)
        self.assertEqual(len(response.context["featured_events"]), 3)
