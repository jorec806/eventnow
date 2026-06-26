from datetime import time
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from registrations.models import Registration, RegistrationSession

from .models import Event, Session, Track


class ServerPathTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.organizer = User.objects.create_user(
            username="server-path-organizer@example.com",
            email="server-path-organizer@example.com",
            password="pass12345",
            role="organizer",
        )
        self.attendee = User.objects.create_user(
            username="server-path-attendee@example.com",
            email="server-path-attendee@example.com",
            password="pass12345",
            role="attendee",
        )
        self.admin = User.objects.create_superuser(
            username="server-path-admin",
            email="server-path-admin@example.com",
            password="pass12345",
        )
        self.event = Event.objects.create(
            organizer=self.organizer,
            title="Server Path Event",
            event_date="2027-07-01",
            start_time="09:00",
            end_time="17:00",
            is_published=True,
        )

    def test_core_urls_are_served_under_eventnow_prefix(self):
        self.assertEqual(reverse("landing"), "/eventnow/")
        self.assertEqual(reverse("accounts:login"), "/eventnow/accounts/login/")
        self.assertEqual(reverse("events:browse"), "/eventnow/browse/")
        self.assertEqual(reverse("events:dashboard"), "/eventnow/events/")
        self.assertEqual(reverse("admin:index"), "/eventnow/admin/")
        self.assertEqual(settings.LOGIN_URL, "/eventnow/accounts/login/")

    def test_root_redirects_to_eventnow_landing(self):
        response = self.client.get("/")
        self.assertRedirects(response, reverse("landing"), fetch_redirect_response=False)

    def test_old_root_level_paths_are_not_exposed(self):
        old_paths = [
            "/accounts/login/",
            "/browse/",
            "/events/",
            "/admin/",
        ]

        for path in old_paths:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 404)

    def test_public_templates_link_to_prefixed_paths(self):
        response = self.client.get(reverse("events:browse"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("landing"))
        self.assertContains(response, reverse("accounts:login"))
        self.assertContains(response, reverse("events:public_event", args=[self.event.slug]))
        self.assertNotContains(response, 'href="/accounts/login/"')
        self.assertNotContains(response, 'href="/browse/"')
        self.assertNotContains(response, 'href="/admin/"')

    def test_authenticated_admin_links_use_prefixed_admin(self):
        self.client.login(username="server-path-admin", password="pass12345")

        response = self.client.get(reverse("landing"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("admin:index"))
        self.assertNotContains(response, 'href="/admin/"')

    def test_ai_widget_uses_prefixed_endpoint_and_no_recommend_quick_button(self):
        self.client.login(username="server-path-attendee@example.com", password="pass12345")

        response = self.client.get(reverse("landing"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-ai-assistant')
        self.assertContains(response, reverse("events:ai_assistant_message"))
        self.assertContains(response, "What can you do?")
        self.assertContains(response, "Help me register")
        self.assertNotContains(response, "Recommend sessions")


class EventCrudTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.organizer = User.objects.create_user(
            username="organizer@example.com",
            email="organizer@example.com",
            password="pass12345",
            role="organizer",
        )
        self.other_organizer = User.objects.create_user(
            username="other@example.com",
            email="other@example.com",
            password="pass12345",
            role="organizer",
        )
        self.attendee = User.objects.create_user(
            username="attendee@example.com",
            email="attendee@example.com",
            password="pass12345",
            role="attendee",
        )

    def test_organizer_can_create_and_list_only_own_events(self):
        self.client.login(username="organizer@example.com", password="pass12345")
        other_event = Event.objects.create(
            organizer=self.other_organizer,
            title="Hidden Event",
            event_date="2026-06-03",
        )

        response = self.client.post(
            reverse("events:event_create"),
            {
                "title": "Created Event",
                "description": "Created from test",
                "event_date": "2026-06-01",
                "start_time": "08:00",
                "end_time": "17:00",
                "location": "Brisbane",
            },
        )

        self.assertRedirects(response, reverse("events:dashboard"))
        event = Event.objects.get(title="Created Event")
        self.assertEqual(event.organizer, self.organizer)

        response = self.client.get(reverse("events:dashboard"))
        self.assertContains(response, "Created Event")
        self.assertContains(response, 'id="authMobileNav"')
        self.assertContains(response, 'data-bs-toggle="offcanvas"')
        self.assertNotContains(response, other_event.title)

    def test_attendee_cannot_access_event_create(self):
        self.client.login(username="attendee@example.com", password="pass12345")

        response = self.client.get(reverse("events:event_create"))

        self.assertRedirects(response, reverse("events:browse"))

    def test_organizer_can_edit_only_own_events(self):
        event = Event.objects.create(
            organizer=self.organizer,
            title="Original Event",
            event_date="2026-07-01",
        )

        self.client.login(username="organizer@example.com", password="pass12345")
        response = self.client.post(
            reverse("events:event_edit", args=[event.pk]),
            {
                "title": "Updated Event",
                "description": "Updated from test",
                "event_date": "2026-07-03",
                "start_time": "08:00",
                "end_time": "17:00",
                "location": "Brisbane",
            },
        )
        event.refresh_from_db()

        self.assertRedirects(response, reverse("events:dashboard"))
        self.assertEqual(event.title, "Updated Event")
        self.assertEqual(event.location, "Brisbane")

        self.client.logout()
        self.client.login(username="other@example.com", password="pass12345")
        response = self.client.get(reverse("events:event_edit", args=[event.pk]))

        self.assertEqual(response.status_code, 404)

    def test_publish_and_delete_are_post_only_and_owner_only(self):
        event = Event.objects.create(
            organizer=self.organizer,
            title="Publish Delete Event",
            event_date="2026-08-01",
        )
        track = Track.objects.create(event=event, name="Main Track", order=1)
        Session.objects.create(
            track=track,
            title="Publishable Session",
            start_time=time(9, 0),
            end_time=time(10, 0),
            capacity=50,
        )

        self.client.login(username="organizer@example.com", password="pass12345")
        response = self.client.get(reverse("events:event_publish", args=[event.pk]))
        event.refresh_from_db()
        self.assertEqual(response.status_code, 405)
        self.assertFalse(event.is_published)

        response = self.client.post(reverse("events:event_publish", args=[event.pk]))
        event.refresh_from_db()
        self.assertRedirects(response, reverse("events:dashboard"))
        self.assertTrue(event.is_published)

        response = self.client.get(reverse("events:browse"))
        self.assertContains(response, "Publish Delete Event")

        self.client.logout()
        self.client.login(username="other@example.com", password="pass12345")
        response = self.client.post(reverse("events:event_delete", args=[event.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Event.objects.filter(pk=event.pk).exists())

        self.client.logout()
        self.client.login(username="organizer@example.com", password="pass12345")
        response = self.client.get(reverse("events:event_delete", args=[event.pk]))
        self.assertEqual(response.status_code, 405)
        self.assertTrue(Event.objects.filter(pk=event.pk).exists())

        response = self.client.post(reverse("events:event_delete", args=[event.pk]))
        self.assertRedirects(response, reverse("events:dashboard"))
        self.assertFalse(Event.objects.filter(pk=event.pk).exists())

    def test_publish_requires_minimum_event_content(self):
        event = Event.objects.create(
            organizer=self.organizer,
            title="Empty Draft",
            event_date="2026-08-02",
        )

        self.client.login(username="organizer@example.com", password="pass12345")
        response = self.client.post(
            reverse("events:event_publish", args=[event.pk]),
            follow=True,
        )
        event.refresh_from_db()

        self.assertRedirects(response, reverse("events:event_manage", args=[event.pk]))
        self.assertFalse(event.is_published)
        self.assertContains(response, "Add at least one track")

        track = Track.objects.create(event=event, name="Main Track", order=1)
        response = self.client.post(
            reverse("events:event_publish", args=[event.pk]),
            follow=True,
        )
        event.refresh_from_db()

        self.assertRedirects(response, reverse("events:event_manage", args=[event.pk]))
        self.assertFalse(event.is_published)
        self.assertContains(response, "Add at least one session")

        Session.objects.create(
            track=track,
            title="Ready Session",
            start_time=time(9, 0),
            end_time=time(10, 0),
            capacity=50,
        )
        response = self.client.post(reverse("events:event_publish", args=[event.pk]))
        event.refresh_from_db()

        self.assertRedirects(response, reverse("events:dashboard"))
        self.assertTrue(event.is_published)


class TrackSessionCrudTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.organizer = User.objects.create_user(
            username="track-owner@example.com",
            email="track-owner@example.com",
            password="pass12345",
            role="organizer",
        )
        self.other_organizer = User.objects.create_user(
            username="track-other@example.com",
            email="track-other@example.com",
            password="pass12345",
            role="organizer",
        )
        self.attendee = User.objects.create_user(
            username="track-attendee@example.com",
            email="track-attendee@example.com",
            password="pass12345",
            role="attendee",
        )
        self.event = Event.objects.create(
            organizer=self.organizer,
            title="Track Session Event",
            event_date="2026-09-01",
        )

    def test_track_create_is_owner_only_and_limited_to_four(self):
        self.client.login(username="track-attendee@example.com", password="pass12345")
        response = self.client.get(reverse("events:event_manage", args=[self.event.pk]))
        self.assertRedirects(response, reverse("events:browse"))

        self.client.logout()
        self.client.login(username="track-other@example.com", password="pass12345")
        response = self.client.get(reverse("events:event_manage", args=[self.event.pk]))
        self.assertEqual(response.status_code, 404)

        self.client.logout()
        self.client.login(username="track-owner@example.com", password="pass12345")
        response = self.client.post(
            reverse("events:track_create", args=[self.event.pk]),
            {"name": "Track 1", "description": "First track"},
        )
        self.assertRedirects(response, reverse("events:event_manage", args=[self.event.pk]))
        self.assertEqual(self.event.tracks.count(), 1)
        self.assertEqual(self.event.tracks.get(name="Track 1").order, 1)

        for order in range(2, 5):
            Track.objects.create(event=self.event, name=f"Track {order}", order=order)

        response = self.client.post(
            reverse("events:track_create", args=[self.event.pk]),
            {"name": "Track 5", "description": "Too many"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "more than 4 tracks")
        self.assertEqual(self.event.tracks.count(), 4)

    def test_track_edit_and_delete_are_owner_only(self):
        track = Track.objects.create(event=self.event, name="Original Track", order=1)

        self.client.login(username="track-owner@example.com", password="pass12345")
        response = self.client.post(
            reverse("events:track_edit", args=[self.event.pk, track.pk]),
            {"name": "Updated Track", "description": "Updated"},
        )
        track.refresh_from_db()
        self.assertRedirects(response, reverse("events:event_manage", args=[self.event.pk]))
        self.assertEqual(track.name, "Updated Track")

        response = self.client.get(reverse("events:track_delete", args=[self.event.pk, track.pk]))
        self.assertEqual(response.status_code, 405)
        self.assertTrue(Track.objects.filter(pk=track.pk).exists())

        self.client.logout()
        self.client.login(username="track-other@example.com", password="pass12345")
        response = self.client.post(reverse("events:track_delete", args=[self.event.pk, track.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Track.objects.filter(pk=track.pk).exists())

        self.client.logout()
        self.client.login(username="track-owner@example.com", password="pass12345")
        response = self.client.post(reverse("events:track_delete", args=[self.event.pk, track.pk]))
        self.assertRedirects(response, reverse("events:event_manage", args=[self.event.pk]))
        self.assertFalse(Track.objects.filter(pk=track.pk).exists())

    def test_session_create_lists_and_blocks_overlap(self):
        track = Track.objects.create(event=self.event, name="Main Track", order=1)

        self.client.login(username="track-owner@example.com", password="pass12345")
        response = self.client.post(
            reverse("events:session_create", args=[self.event.pk, track.pk]),
            {
                "title": "Session One",
                "description": "First session",
                "speaker_name": "Speaker A",
                "start_time": "09:00",
                "end_time": "10:00",
                "capacity": 50,
            },
        )
        self.assertRedirects(response, reverse("events:event_manage", args=[self.event.pk]))
        self.assertEqual(track.sessions.count(), 1)

        response = self.client.get(reverse("events:event_manage", args=[self.event.pk]))
        self.assertContains(response, "Session One")

        response = self.client.post(
            reverse("events:session_create", args=[self.event.pk, track.pk]),
            {
                "title": "Overlap Session",
                "description": "Should fail",
                "speaker_name": "Speaker B",
                "start_time": "09:30",
                "end_time": "10:30",
                "capacity": 50,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "overlaps")
        self.assertEqual(track.sessions.count(), 1)

    def test_event_manager_uses_accessible_track_toggle(self):
        track = Track.objects.create(event=self.event, name="Accessible Track", order=1)

        self.client.login(username="track-owner@example.com", password="pass12345")
        response = self.client.get(reverse("events:event_manage", args=[self.event.pk]))

        self.assertContains(response, 'class="track-prototype-toggle')
        self.assertContains(response, f'aria-controls="trackContent{track.pk}"')
        self.assertContains(response, 'aria-expanded="true"')

    def test_session_edit_and_delete_are_owner_only(self):
        track = Track.objects.create(event=self.event, name="Main Track", order=1)
        session = Session.objects.create(
            track=track,
            title="Original Session",
            start_time=time(9, 0),
            end_time=time(10, 0),
            capacity=20,
        )

        self.client.login(username="track-owner@example.com", password="pass12345")
        response = self.client.post(
            reverse("events:session_edit", args=[self.event.pk, session.pk]),
            {
                "title": "Updated Session",
                "description": "Updated",
                "speaker_name": "Speaker C",
                "start_time": "10:30",
                "end_time": "11:30",
                "capacity": 25,
            },
        )
        session.refresh_from_db()
        self.assertRedirects(response, reverse("events:event_manage", args=[self.event.pk]))
        self.assertEqual(session.title, "Updated Session")
        self.assertEqual(session.capacity, 25)

        response = self.client.get(reverse("events:session_delete", args=[self.event.pk, session.pk]))
        self.assertEqual(response.status_code, 405)
        self.assertTrue(Session.objects.filter(pk=session.pk).exists())

        self.client.logout()
        self.client.login(username="track-other@example.com", password="pass12345")
        response = self.client.post(reverse("events:session_delete", args=[self.event.pk, session.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Session.objects.filter(pk=session.pk).exists())

        self.client.logout()
        self.client.login(username="track-owner@example.com", password="pass12345")
        response = self.client.post(reverse("events:session_delete", args=[self.event.pk, session.pk]))
        self.assertRedirects(response, reverse("events:event_manage", args=[self.event.pk]))
        self.assertFalse(Session.objects.filter(pk=session.pk).exists())


class ScheduleViewTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.organizer = User.objects.create_user(
            username="schedule-owner@example.com",
            email="schedule-owner@example.com",
            password="pass12345",
            role="organizer",
        )
        self.other_organizer = User.objects.create_user(
            username="schedule-other@example.com",
            email="schedule-other@example.com",
            password="pass12345",
            role="organizer",
        )
        self.attendee = User.objects.create_user(
            username="schedule-attendee@example.com",
            email="schedule-attendee@example.com",
            password="pass12345",
            role="attendee",
        )
        self.event = Event.objects.create(
            organizer=self.organizer,
            title="Schedule Event",
            event_date="2026-10-01",
        )
        self.main_track = Track.objects.create(
            event=self.event,
            name="Main Stage",
            order=1,
        )
        self.workshop_track = Track.objects.create(
            event=self.event,
            name="Workshops",
            order=2,
        )

    def make_time(self, hour, minute=0):
        return time(hour, minute)

    def test_schedule_view_is_owner_only(self):
        self.client.login(username="schedule-attendee@example.com", password="pass12345")
        response = self.client.get(reverse("events:event_schedule", args=[self.event.pk]))
        self.assertRedirects(response, reverse("events:browse"))

        self.client.logout()
        self.client.login(username="schedule-other@example.com", password="pass12345")
        response = self.client.get(reverse("events:event_schedule", args=[self.event.pk]))
        self.assertEqual(response.status_code, 404)

    def test_schedule_view_shows_tracks_and_scheduled_sessions(self):
        Session.objects.create(
            track=self.main_track,
            title="Opening Keynote",
            speaker_name="Alex Rivera",
            start_time=self.make_time(9),
            end_time=self.make_time(10),
            capacity=100,
        )
        Session.objects.create(
            track=self.workshop_track,
            title="Django Workshop",
            speaker_name="Sam Lee",
            start_time=self.make_time(9, 30),
            end_time=self.make_time(10, 30),
            capacity=40,
        )
        Session.objects.create(
            track=self.main_track,
            title="Needs a Time",
            capacity=20,
        )

        self.client.login(username="schedule-owner@example.com", password="pass12345")
        response = self.client.get(reverse("events:event_schedule", args=[self.event.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Schedule Event")
        self.assertContains(response, "Main Stage")
        self.assertContains(response, "Workshops")
        self.assertContains(response, "09:00")
        self.assertContains(response, "09:30")
        self.assertContains(response, "Opening Keynote")
        self.assertContains(response, "Django Workshop")
        self.assertNotContains(response, "Needs a Time")
        self.assertNotContains(response, "Unscheduled")


class PublicRegistrationTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.organizer = User.objects.create_user(
            username="public-owner@example.com",
            email="public-owner@example.com",
            password="pass12345",
            role="organizer",
        )
        self.attendee = User.objects.create_user(
            username="public-attendee@example.com",
            email="public-attendee@example.com",
            password="pass12345",
            role="attendee",
        )
        self.second_attendee = User.objects.create_user(
            username="second-attendee@example.com",
            email="second-attendee@example.com",
            password="pass12345",
            role="attendee",
        )
        self.event = Event.objects.create(
            organizer=self.organizer,
            title="Published Conference",
            description="A public event for attendees.",
            event_date="2026-11-01",
            location="Brisbane",
            is_published=True,
        )
        self.draft_event = Event.objects.create(
            organizer=self.organizer,
            title="Draft Conference",
            event_date="2026-12-01",
            is_published=False,
        )
        self.track = Track.objects.create(event=self.event, name="Main Stage", order=1)
        self.session = Session.objects.create(
            track=self.track,
            title="Opening Session",
            speaker_name="Casey Nguyen",
            start_time=time(9, 0),
            end_time=time(10, 0),
            capacity=2,
        )

    def test_browse_and_public_event_show_only_published_events(self):
        response = self.client.get(reverse("events:browse"))
        self.assertContains(response, "Published Conference")
        self.assertContains(response, 'name="q"')
        self.assertContains(response, "Search events")
        self.assertContains(response, "public-page-shell")
        self.assertContains(response, "public-main")
        self.assertContains(response, "event-card-grid")
        self.assertContains(response, "public-events-grid")
        self.assertContains(response, "public-event-card")
        self.assertContains(response, 'id="publicMobileNav"')
        self.assertContains(response, 'data-bs-toggle="offcanvas"')
        self.assertContains(response, reverse("events:public_event", args=[self.event.slug]))
        self.assertNotContains(response, "Draft Conference")
        self.assertNotContains(response, ">Published<")

        response = self.client.get(reverse("events:public_event", args=[self.event.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Opening Session")
        self.assertContains(response, "2/2 spots")

        response = self.client.get(reverse("events:public_event", args=[self.draft_event.slug]))
        self.assertEqual(response.status_code, 404)

    def test_browse_search_filters_published_events(self):
        robotics_event = Event.objects.create(
            organizer=self.organizer,
            title="Robotics Expo",
            description="Autonomous systems and engineering demos.",
            event_date="2026-11-08",
            location="Brisbane Robotics Lab",
            is_published=True,
        )
        robotics_track = Track.objects.create(event=robotics_event, name="Hardware Lab", order=1)
        Session.objects.create(
            track=robotics_track,
            title="Robot Sensors",
            speaker_name="Ari Chen",
            start_time=time(11, 0),
            end_time=time(12, 0),
        )

        response = self.client.get(reverse("events:browse"), {"q": "robot"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Robotics Expo")
        self.assertContains(response, 'value="robot"')
        self.assertContains(response, "Showing results for")
        self.assertNotContains(response, "Published Conference")

        response = self.client.get(reverse("events:browse"), {"q": "Casey Nguyen"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Published Conference")
        self.assertNotContains(response, "Robotics Expo")

    def test_browse_search_shows_empty_state(self):
        response = self.client.get(reverse("events:browse"), {"q": "waterfalls"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No events found")
        self.assertContains(response, "Clear search")
        self.assertNotContains(response, "Published Conference")

    def test_browse_search_does_not_duplicate_event_cards_when_multiple_sessions_match(self):
        Session.objects.create(
            track=self.track,
            title="Closing Session",
            speaker_name="Casey Nguyen",
            start_time=time(11, 0),
            end_time=time(12, 0),
        )

        response = self.client.get(reverse("events:browse"), {"q": "Casey Nguyen"})
        content = response.content.decode("utf-8")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Published Conference")
        self.assertEqual(content.count("Published Conference"), 1)

    def test_browse_marks_events_registered_by_current_attendee(self):
        registration = Registration.objects.create(
            event=self.event,
            attendee=self.attendee,
        )
        RegistrationSession.objects.create(
            registration=registration,
            session=self.session,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        response = self.client.get(reverse("events:browse"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Registered")
        self.assertNotContains(response, ">Published<")

    def test_ai_assistant_widget_is_attendee_only(self):
        response = self.client.get(reverse("events:browse"))
        self.assertNotContains(response, 'data-ai-assistant')
        self.assertNotContains(response, 'js/ai_assistant.js')
        response = self.client.get(reverse("landing"))
        self.assertNotContains(response, 'data-ai-assistant')
        self.assertNotContains(response, 'js/ai_assistant.js')

        self.client.login(username="public-owner@example.com", password="pass12345")
        response = self.client.get(reverse("events:browse"))
        self.assertNotContains(response, 'data-ai-assistant')
        self.assertNotContains(response, 'js/ai_assistant.js')
        response = self.client.get(reverse("landing"))
        self.assertNotContains(response, 'data-ai-assistant')
        self.assertNotContains(response, 'js/ai_assistant.js')

        self.client.logout()
        self.client.login(username="public-attendee@example.com", password="pass12345")
        response = self.client.get(reverse("events:browse"))
        self.assertContains(response, 'data-ai-assistant')
        self.assertContains(response, "EventNow AI Assistant")
        self.assertContains(response, "What can you do?")
        self.assertContains(response, "Help me register")
        self.assertNotContains(response, "Recommend sessions")
        self.assertContains(response, 'hx-post="' + reverse("events:ai_assistant_message") + '"')
        self.assertContains(response, 'hx-target="#aiAssistantMessages"')
        self.assertContains(response, 'hx-swap="beforeend"')
        self.assertContains(response, 'js/ai_assistant.js')

        response = self.client.get(reverse("landing"))
        self.assertContains(response, 'data-ai-assistant')
        self.assertContains(response, "EventNow AI Assistant")
        self.assertContains(response, 'js/ai_assistant.js')

    def test_ai_assistant_endpoint_requires_attendee_and_post(self):
        url = reverse("events:ai_assistant_message")

        response = self.client.post(url, {"message": "help"})
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

        self.client.login(username="public-owner@example.com", password="pass12345")
        response = self.client.post(url, {"message": "help"})
        self.assertRedirects(response, reverse("events:dashboard"))

        self.client.logout()
        self.client.login(username="public-attendee@example.com", password="pass12345")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 405)

    def test_ai_assistant_endpoint_uses_eventnow_data(self):
        registration = Registration.objects.create(
            event=self.event,
            attendee=self.attendee,
        )
        RegistrationSession.objects.create(
            registration=registration,
            session=self.session,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        with patch("events.views.get_ai_session_recommendation", return_value=None):
            response = self.client.post(
                reverse("events:ai_assistant_message"),
                {
                    "command": "recommend",
                    "message": "I like opening keynotes",
                    "event_slug": self.event.slug,
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "I like opening keynotes")
        self.assertContains(response, "Published Conference")
        self.assertContains(response, "Opening Session")
        self.assertContains(response, "Casey Nguyen")
        self.assertContains(response, f"/events/{self.event.slug}/register/")

        response = self.client.post(
            reverse("events:ai_assistant_message"),
            {"command": "cancel", "message": "Help me cancel"},
        )

        self.assertContains(response, "Help me cancel")
        self.assertContains(response, "Published Conference")
        self.assertContains(response, "/my-events/")
        registration.refresh_from_db()
        self.assertEqual(registration.status, Registration.STATUS_CONFIRMED)

    def test_ai_assistant_capabilities_are_easy_to_scan(self):
        self.client.login(username="public-attendee@example.com", password="pass12345")
        response = self.client.post(
            reverse("events:ai_assistant_message"),
            {"command": "capabilities", "message": "What can you do?"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Thanks for asking")
        self.assertContains(response, "- Explain published EventNow events")
        self.assertContains(response, "- Use AI to recommend events or sessions")

    def test_ai_assistant_endpoint_can_use_llm_recommendation(self):
        self.client.login(username="public-attendee@example.com", password="pass12345")

        with patch(
            "events.views.get_ai_session_recommendation",
            return_value=(
                "I recommend Opening Session because it matches your Django interest. "
                "Confirm your selections in the registration form."
            ),
        ) as mocked_recommendation:
            response = self.client.post(
                reverse("events:ai_assistant_message"),
                {
                    "command": "recommend",
                    "message": "I like Django beginner talks",
                    "event_slug": self.event.slug,
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "I recommend Opening Session")
        self.assertContains(response, f"/events/{self.event.slug}/register/")
        self.assertTrue(mocked_recommendation.called)

    def test_ai_assistant_registration_intent_does_not_trigger_recommendations(self):
        self.client.login(username="public-attendee@example.com", password="pass12345")

        with patch(
            "events.views.get_ai_message_intent",
            return_value={"intent": "register_guidance", "preferences": ""},
        ):
            with patch("events.views.get_ai_session_recommendation") as mocked_recommendation:
                response = self.client.post(
                    reverse("events:ai_assistant_message"),
                    {
                        "message": "I am in the event I want to register",
                        "event_slug": self.event.slug,
                    },
                )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You can register to Published Conference")
        self.assertContains(response, f"/events/{self.event.slug}/register/")
        self.assertFalse(mocked_recommendation.called)

    def test_ai_assistant_uses_ai_intent_classifier_for_open_messages(self):
        self.client.login(username="public-attendee@example.com", password="pass12345")

        with patch(
            "events.views.get_ai_message_intent",
            return_value={"intent": "ask_preferences", "preferences": ""},
        ) as mocked_classifier:
            response = self.client.post(
                reverse("events:ai_assistant_message"),
                {
                    "message": "I am bored, find me an event",
                    "event_slug": self.event.slug,
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "I can recommend events, but I need your interests first")
        self.assertTrue(mocked_classifier.called)

    def test_ai_assistant_asks_for_preferences_before_recommending(self):
        self.client.login(username="public-attendee@example.com", password="pass12345")

        with patch("events.views.get_ai_session_recommendation") as mocked_recommendation:
            response = self.client.post(
                reverse("events:ai_assistant_message"),
                {
                    "command": "recommend",
                    "message": "Recommend sessions",
                    "event_slug": self.event.slug,
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "I need your interests first")
        self.assertContains(response, "beginner-friendly talks")
        self.assertFalse(mocked_recommendation.called)

    def test_ai_assistant_asks_for_event_interests_when_request_is_too_vague(self):
        self.client.login(username="public-attendee@example.com", password="pass12345")

        with patch(
            "events.views.get_ai_message_intent",
            return_value={"intent": "ask_preferences", "preferences": ""},
        ):
            with patch("events.views.get_ai_session_recommendation") as mocked_session_ai:
                with patch("events.views.get_ai_event_recommendation") as mocked_event_ai:
                    response = self.client.post(
                        reverse("events:ai_assistant_message"),
                        {
                            "message": "I am bored, find me an event",
                            "event_slug": self.event.slug,
                        },
                    )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "I can recommend events, but I need your interests first")
        self.assertContains(response, "music, art, cooking")
        self.assertFalse(mocked_session_ai.called)
        self.assertFalse(mocked_event_ai.called)

    def test_ai_assistant_can_recommend_published_events_without_current_event(self):
        Event.objects.create(
            organizer=self.organizer,
            title="Robotics Expo",
            description="Robotics, autonomous systems and engineering demos.",
            event_date="2026-11-08",
            location="Brisbane Robotics Lab",
            is_published=True,
        )
        Event.objects.create(
            organizer=self.organizer,
            title="Hidden Robotics Draft",
            description="This draft should not be recommended.",
            event_date="2026-11-09",
            location="Brisbane",
            is_published=False,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        with patch("events.views.get_ai_event_recommendation", return_value=None):
            response = self.client.post(
                reverse("events:ai_assistant_message"),
                {
                    "command": "recommend",
                    "message": "I like robotics and engineering",
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "I like robotics and engineering")
        self.assertContains(response, "Robotics Expo")
        self.assertNotContains(response, "Hidden Robotics Draft")
        self.assertContains(response, "/browse/")

    def test_ai_assistant_does_not_recommend_already_registered_events(self):
        Registration.objects.create(
            event=self.event,
            attendee=self.attendee,
        )
        Event.objects.create(
            organizer=self.organizer,
            title="Robotics Expo",
            description="Robotics and engineering demos.",
            event_date="2026-11-08",
            location="Brisbane Robotics Lab",
            is_published=True,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        with patch("events.views.get_ai_event_recommendation", return_value=None):
            response = self.client.post(
                reverse("events:ai_assistant_message"),
                {
                    "command": "recommend",
                    "message": "I like robotics",
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Published Conference on")
        self.assertContains(response, "Robotics Expo")

    def test_ai_assistant_does_not_force_unrelated_recommendations(self):
        self.client.login(username="public-attendee@example.com", password="pass12345")
        with patch("events.views.get_ai_event_recommendation", return_value=None) as mocked_recommendation:
            response = self.client.post(
                reverse("events:ai_assistant_message"),
                {
                    "command": "recommend",
                    "message": "I like road trips",
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "could not find a published EventNow event")
        self.assertNotContains(response, "Published Conference")
        self.assertTrue(mocked_recommendation.called)

    def test_ai_assistant_can_use_llm_for_published_event_recommendations(self):
        self.client.login(username="public-attendee@example.com", password="pass12345")

        with patch(
            "events.views.get_ai_event_recommendation",
            return_value="I recommend Published Conference because it matches your interests.",
        ) as mocked_recommendation:
            response = self.client.post(
                reverse("events:ai_assistant_message"),
                {
                    "command": "recommend",
                    "message": "I like public conference events",
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "I recommend Published Conference")
        self.assertContains(response, "/browse/")
        self.assertTrue(mocked_recommendation.called)

    def test_ai_assistant_truncates_overlong_messages_before_ai_classification(self):
        long_message = "linux " * 80
        self.client.login(username="public-attendee@example.com", password="pass12345")

        with patch(
            "events.views.get_ai_message_intent",
            return_value={"intent": "recommend_events", "preferences": "linux"},
        ) as mocked_classifier:
            with patch(
                "events.views.get_ai_event_recommendation",
                return_value="I found Linux-related options.",
            ):
                response = self.client.post(
                    reverse("events:ai_assistant_message"),
                    {"message": long_message},
                )

        classified_message = mocked_classifier.call_args[0][0]

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(classified_message), 240)
        self.assertContains(response, "I found Linux-related options.")

    def test_ai_assistant_limits_event_context_and_excludes_unavailable_events(self):
        registered_event = Event.objects.create(
            organizer=self.organizer,
            title="Registered AI Event",
            description="AI event already registered by the attendee.",
            event_date="2026-11-05",
            is_published=True,
        )
        Registration.objects.create(event=registered_event, attendee=self.attendee)
        Event.objects.create(
            organizer=self.organizer,
            title="Draft AI Event",
            description="Draft event should not be sent to AI.",
            event_date="2026-11-06",
            is_published=False,
        )

        for index in range(45):
            Event.objects.create(
                organizer=self.organizer,
                title=f"Available AI Event {index}",
                description="AI, data and technology practice.",
                event_date="2026-12-01",
                is_published=True,
            )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        with patch(
            "events.views.get_ai_message_intent",
            return_value={"intent": "recommend_events", "preferences": "AI"},
        ):
            with patch(
                "events.views.get_ai_event_recommendation",
                return_value="I found AI events.",
            ) as mocked_recommendation:
                response = self.client.post(
                    reverse("events:ai_assistant_message"),
                    {"message": "I want AI events"},
                )

        candidate_events = mocked_recommendation.call_args[0][0]
        candidate_titles = [event.title for event in candidate_events]

        self.assertEqual(response.status_code, 200)
        self.assertLessEqual(len(candidate_events), 40)
        self.assertNotIn("Registered AI Event", candidate_titles)
        self.assertNotIn("Draft AI Event", candidate_titles)
        self.assertTrue(any(title.startswith("Available AI Event") for title in candidate_titles))

    def test_ai_assistant_treats_free_text_preferences_as_recommendations(self):
        Event.objects.create(
            organizer=self.organizer,
            title="Linux Practice Day",
            description="Linux servers, command line and deployment practice.",
            event_date="2026-11-10",
            location="Brisbane Tech Hub",
            is_published=True,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        with patch(
            "events.views.get_ai_message_intent",
            return_value={"intent": "recommend_events", "preferences": "Linux deployment"},
        ):
            with patch(
                "events.views.get_ai_event_recommendation",
                return_value="Linux Practice Day is a strong fit because you want Linux skills.",
            ) as mocked_recommendation:
                response = self.client.post(
                    reverse("events:ai_assistant_message"),
                    {"message": "I want to learn Linux deployment"},
                )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Linux Practice Day is a strong fit")
        self.assertTrue(mocked_recommendation.called)

    def test_ai_assistant_sends_all_available_events_to_ai_for_semantic_matching(self):
        games_event = Event.objects.create(
            organizer=self.organizer,
            title="Indie Games Brisbane DevCon",
            description="Game development, publishing and creative production.",
            event_date="2026-11-10",
            location="Brisbane",
            is_published=True,
        )
        Event.objects.create(
            organizer=self.organizer,
            title="Hidden Games Draft",
            description="This draft should not be sent to the AI.",
            event_date="2026-11-11",
            location="Brisbane",
            is_published=False,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        with patch(
            "events.views.get_ai_message_intent",
            return_value={"intent": "recommend_events", "preferences": "videogames"},
        ):
            with patch(
                "events.views.get_ai_event_recommendation",
                return_value="Indie Games Brisbane DevCon is a strong videogames match.",
            ) as mocked_recommendation:
                response = self.client.post(
                    reverse("events:ai_assistant_message"),
                    {"message": "mmm videogames?"},
                )

        candidate_events = mocked_recommendation.call_args[0][0]
        candidate_titles = [event.title for event in candidate_events]

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Indie Games Brisbane DevCon is a strong videogames match")
        self.assertIn("Published Conference", candidate_titles)
        self.assertIn(games_event.title, candidate_titles)
        self.assertNotIn("Hidden Games Draft", candidate_titles)

    def test_ai_assistant_does_not_use_current_event_when_topic_does_not_match(self):
        Event.objects.create(
            organizer=self.organizer,
            title="Linux Practice Day",
            description="Linux servers, command line and deployment practice.",
            event_date="2026-11-10",
            location="Brisbane Tech Hub",
            is_published=True,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        with patch(
            "events.views.get_ai_message_intent",
            return_value={"intent": "recommend_sessions", "preferences": "Linux"},
        ):
            with patch("events.views.get_ai_session_recommendation") as mocked_session_ai:
                with patch(
                    "events.views.get_ai_event_recommendation",
                    return_value="Linux Practice Day is the best match for Linux.",
                ) as mocked_event_ai:
                    response = self.client.post(
                        reverse("events:ai_assistant_message"),
                        {
                            "message": "I want Linux recommendations",
                            "event_slug": self.event.slug,
                        },
                    )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Linux Practice Day is the best match")
        self.assertFalse(mocked_session_ai.called)
        self.assertTrue(mocked_event_ai.called)

    def test_ai_assistant_can_show_registered_schedule_from_database(self):
        registration = Registration.objects.create(
            event=self.event,
            attendee=self.attendee,
        )
        RegistrationSession.objects.create(
            registration=registration,
            session=self.session,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        with patch(
            "events.views.get_ai_message_intent",
            return_value={"intent": "my_schedule", "preferences": ""},
        ):
            response = self.client.post(
                reverse("events:ai_assistant_message"),
                {"message": "Show my schedule"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Here is your current EventNow schedule")
        self.assertContains(response, "Published Conference")
        self.assertContains(response, "Opening Session")
        self.assertContains(response, "09:00-10:00")
        self.assertContains(response, "/my-events/")

    def test_ai_assistant_can_fall_back_when_intent_classifier_is_unavailable(self):
        Event.objects.create(
            organizer=self.organizer,
            title="Linux Practice Day",
            description="Linux servers, command line and deployment practice.",
            event_date="2026-11-10",
            location="Brisbane Tech Hub",
            is_published=True,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        with patch("events.views.get_ai_message_intent", return_value=None):
            with patch(
                "events.views.get_ai_event_recommendation",
                return_value="Linux Practice Day is a strong fit because you want Linux skills.",
            ) as mocked_recommendation:
                response = self.client.post(
                    reverse("events:ai_assistant_message"),
                    {"message": "I want to learn Linux deployment"},
                )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Linux Practice Day is a strong fit")
        self.assertTrue(mocked_recommendation.called)

    def test_ai_assistant_can_show_registered_schedule_from_database_without_ai_classifier(self):
        registration = Registration.objects.create(
            event=self.event,
            attendee=self.attendee,
        )
        RegistrationSession.objects.create(
            registration=registration,
            session=self.session,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        with patch("events.views.get_ai_message_intent", return_value=None):
            response = self.client.post(
                reverse("events:ai_assistant_message"),
                {"message": "Show my schedule"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Here is your current EventNow schedule")
        self.assertContains(response, "Published Conference")
        self.assertContains(response, "Opening Session")
        self.assertContains(response, "09:00-10:00")
        self.assertContains(response, "/my-events/")

    def test_ai_assistant_treats_free_text_preferences_as_recommendations_legacy(self):
        Event.objects.create(
            organizer=self.organizer,
            title="Linux Practice Day",
            description="Linux servers, command line and deployment practice.",
            event_date="2026-11-10",
            location="Brisbane Tech Hub",
            is_published=True,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        with patch("events.views.get_ai_message_intent", return_value=None):
            with patch(
                "events.views.get_ai_event_recommendation",
                return_value="Linux Practice Day is a strong fit because you want Linux skills.",
            ) as mocked_recommendation:
                response = self.client.post(
                    reverse("events:ai_assistant_message"),
                    {"message": "I want to learn Linux deployment"},
                )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Linux Practice Day is a strong fit")
        self.assertTrue(mocked_recommendation.called)

    def test_ai_assistant_keeps_temporary_session_history(self):
        self.client.login(username="public-attendee@example.com", password="pass12345")
        response = self.client.post(
            reverse("events:ai_assistant_message"),
            {"command": "capabilities", "message": "What can you do?"},
        )

        self.assertEqual(response.status_code, 200)
        session = self.client.session
        self.assertIn("ai_chat_history", session)
        self.assertEqual(session["ai_chat_history"][0]["role"], "user")
        self.assertEqual(session["ai_chat_history"][1]["role"], "assistant")

        response = self.client.get(reverse("events:browse"))
        self.assertContains(response, "What can you do?")
        self.assertContains(response, "Thanks for asking")
        self.assertContains(response, "- Use AI to recommend events or sessions")

        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("landing"))
        session = self.client.session
        self.assertNotIn("ai_chat_history", session)

    def test_attendee_can_register_with_selected_sessions_once(self):
        self.client.login(username="public-attendee@example.com", password="pass12345")
        response = self.client.post(
            reverse("events:event_register", args=[self.event.slug]),
            {"sessions": [self.session.pk]},
        )

        self.assertRedirects(response, reverse("events:public_event", args=[self.event.slug]))
        registration = Registration.objects.get(event=self.event, attendee=self.attendee)
        self.assertTrue(
            RegistrationSession.objects.filter(
                registration=registration,
                session=self.session,
            ).exists()
        )

        response = self.client.post(
            reverse("events:event_register", args=[self.event.slug]),
            {"sessions": [self.session.pk]},
        )
        self.assertRedirects(response, reverse("events:public_event", args=[self.event.slug]))
        self.assertEqual(Registration.objects.filter(event=self.event, attendee=self.attendee).count(), 1)

    def test_attendee_can_view_registered_events(self):
        registration = Registration.objects.create(
            event=self.event,
            attendee=self.attendee,
        )
        RegistrationSession.objects.create(
            registration=registration,
            session=self.session,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        response = self.client.get(reverse("events:attendee_events"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "My Events")
        self.assertContains(response, "Published Conference")
        self.assertContains(response, "1 selected session")
        self.assertContains(response, "event-card-grid")
        self.assertContains(response, "attendee-events-grid")
        self.assertContains(response, "attendee-event-card")
        self.assertContains(response, reverse("events:public_event", args=[self.event.slug]))
        self.assertContains(response, reverse("events:attendee_schedule", args=[self.event.slug]))
        self.assertContains(response, "View event")
        self.assertContains(response, "View my schedule")
        self.assertContains(response, "Cancel registration")
        self.assertContains(response, reverse("events:cancel_registration", args=[self.event.slug]))
        self.assertNotContains(response, "Registered")

    def test_attendee_can_cancel_and_re_register_for_event(self):
        registration = Registration.objects.create(
            event=self.event,
            attendee=self.attendee,
        )
        RegistrationSession.objects.create(
            registration=registration,
            session=self.session,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        response = self.client.get(reverse("events:cancel_registration", args=[self.event.slug]))
        self.assertEqual(response.status_code, 405)

        response = self.client.post(reverse("events:cancel_registration", args=[self.event.slug]))
        self.assertRedirects(response, reverse("events:attendee_events"))
        registration.refresh_from_db()
        self.assertEqual(registration.status, Registration.STATUS_CANCELLED)
        self.assertEqual(self.session.confirmed_registration_count, 0)

        response = self.client.get(reverse("events:attendee_events"))
        self.assertNotContains(response, "Published Conference")

        response = self.client.get(reverse("events:browse"))
        self.assertNotContains(response, "Registered")

        response = self.client.post(
            reverse("events:event_register", args=[self.event.slug]),
            {"sessions": [self.session.pk]},
        )
        self.assertRedirects(response, reverse("events:public_event", args=[self.event.slug]))
        registration.refresh_from_db()
        self.assertEqual(registration.status, Registration.STATUS_CONFIRMED)
        self.assertEqual(Registration.objects.filter(event=self.event, attendee=self.attendee).count(), 1)
        self.assertTrue(
            RegistrationSession.objects.filter(
                registration=registration,
                session=self.session,
            ).exists()
        )
        self.assertEqual(self.session.confirmed_registration_count, 1)

    def test_unpublished_registered_event_is_hidden_from_attendee_events(self):
        Registration.objects.create(
            event=self.draft_event,
            attendee=self.attendee,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        response = self.client.get(reverse("events:attendee_events"))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Draft Conference")
        self.assertNotContains(
            response,
            reverse("events:attendee_schedule", args=[self.draft_event.slug]),
        )

        response = self.client.get(
            reverse("events:attendee_schedule", args=[self.draft_event.slug]),
            follow=True,
        )

        self.assertRedirects(response, reverse("events:attendee_events"))
        self.assertContains(response, "This event is no longer available.")

    def test_registered_attendee_can_view_read_only_schedule(self):
        registration = Registration.objects.create(
            event=self.event,
            attendee=self.attendee,
        )
        RegistrationSession.objects.create(
            registration=registration,
            session=self.session,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        response = self.client.get(reverse("events:public_event", args=[self.event.slug]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "View My Schedule")
        self.assertNotContains(response, "Register for Sessions")

        response = self.client.get(reverse("events:attendee_schedule", args=[self.event.slug]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "My Schedule")
        self.assertContains(response, "Opening Session")
        self.assertContains(response, "Casey Nguyen")
        self.assertNotContains(response, "Complete Registration")

    def test_unregistered_attendee_cannot_view_personal_schedule(self):
        self.client.login(username="public-attendee@example.com", password="pass12345")
        response = self.client.get(reverse("events:attendee_schedule", args=[self.event.slug]))

        self.assertRedirects(response, reverse("events:event_register", args=[self.event.slug]))

    def test_register_page_uses_interactive_schedule(self):
        Track.objects.create(event=self.event, name="Workshop Room", order=2)
        self.client.login(username="public-attendee@example.com", password="pass12345")

        response = self.client.get(reverse("events:event_register", args=[self.event.slug]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Choose from the event timetable")
        self.assertContains(response, "data-session-card")
        self.assertContains(response, "data-session-checkbox")
        self.assertContains(response, 'aria-pressed="false"')
        self.assertContains(response, "Select Opening Session from 09:00 to 10:00")
        self.assertContains(response, "Free time")
        self.assertNotContains(response, "Your Details")

    def test_attendee_cannot_register_for_clashing_sessions(self):
        second_track = Track.objects.create(
            event=self.event,
            name="Second Stage",
            order=2,
        )
        clashing_session = Session.objects.create(
            track=second_track,
            title="Clashing Session",
            speaker_name="Jordan Lee",
            start_time=time(9, 30),
            end_time=time(10, 30),
            capacity=20,
        )

        self.client.login(username="public-attendee@example.com", password="pass12345")
        response = self.client.post(
            reverse("events:event_register", args=[self.event.slug]),
            {"sessions": [self.session.pk, clashing_session.pk]},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "clashes with")
        self.assertFalse(
            Registration.objects.filter(
                event=self.event,
                attendee=self.attendee,
            ).exists()
        )

    def test_register_requires_attendee_and_blocks_full_sessions(self):
        response = self.client.get(reverse("events:event_register", args=[self.event.slug]))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

        self.client.login(username="public-owner@example.com", password="pass12345")
        response = self.client.get(reverse("events:event_register", args=[self.event.slug]))
        self.assertRedirects(response, reverse("events:dashboard"))

        Registration.objects.create(event=self.event, attendee=self.attendee)
        registration = Registration.objects.get(event=self.event, attendee=self.attendee)
        RegistrationSession.objects.create(registration=registration, session=self.session)

        self.session.capacity = 1
        self.session.save()

        self.client.logout()
        self.client.login(username="second-attendee@example.com", password="pass12345")
        response = self.client.post(
            reverse("events:event_register", args=[self.event.slug]),
            {"sessions": [self.session.pk]},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "full capacity")
        self.assertFalse(
            Registration.objects.filter(
                event=self.event,
                attendee=self.second_attendee,
            ).exists()
        )


class RegistrationManagerTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.organizer = User.objects.create_user(
            username="manager-owner@example.com",
            email="manager-owner@example.com",
            password="pass12345",
            role="organizer",
        )
        self.other_organizer = User.objects.create_user(
            username="manager-other@example.com",
            email="manager-other@example.com",
            password="pass12345",
            role="organizer",
        )
        self.attendee = User.objects.create_user(
            username="manager-attendee@example.com",
            email="manager-attendee@example.com",
            password="pass12345",
            first_name="Jamie",
            last_name="Chen",
            role="attendee",
        )
        self.cancelled_attendee = User.objects.create_user(
            username="manager-cancelled@example.com",
            email="manager-cancelled@example.com",
            password="pass12345",
            first_name="Taylor",
            last_name="Morgan",
            role="attendee",
        )
        self.event = Event.objects.create(
            organizer=self.organizer,
            title="Registration Manager Event",
            event_date="2027-01-01",
        )
        self.track = Track.objects.create(event=self.event, name="Main Track", order=1)
        self.session = Session.objects.create(
            track=self.track,
            title="Capacity Session",
            start_time=time(9, 0),
            end_time=time(10, 0),
            capacity=3,
        )

    def test_registration_manager_is_owner_only(self):
        self.client.login(username="manager-attendee@example.com", password="pass12345")
        response = self.client.get(reverse("events:event_registrations", args=[self.event.pk]))
        self.assertRedirects(response, reverse("events:browse"))

        self.client.logout()
        self.client.login(username="manager-other@example.com", password="pass12345")
        response = self.client.get(reverse("events:event_registrations", args=[self.event.pk]))
        self.assertEqual(response.status_code, 404)

    def test_registration_manager_shows_attendees_and_selected_sessions(self):
        registration = Registration.objects.create(
            event=self.event,
            attendee=self.attendee,
        )
        RegistrationSession.objects.create(
            registration=registration,
            session=self.session,
        )
        cancelled_registration = Registration.objects.create(
            event=self.event,
            attendee=self.cancelled_attendee,
            status=Registration.STATUS_CANCELLED,
        )
        RegistrationSession.objects.create(
            registration=cancelled_registration,
            session=self.session,
        )

        self.client.login(username="manager-owner@example.com", password="pass12345")
        response = self.client.get(reverse("events:event_registrations", args=[self.event.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Registration Manager Event")
        self.assertContains(response, "Jamie Chen")
        self.assertContains(response, "manager-attendee@example.com")
        self.assertContains(response, "Taylor Morgan")
        self.assertContains(response, "Capacity Session")
        self.assertContains(response, "Confirmed")
        self.assertContains(response, "Cancelled")
        self.assertNotContains(response, "Session Capacity")
        self.assertNotContains(response, "1/3 confirmed")


class FullFlowSmokeTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.organizer = User.objects.create_user(
            username="flow-organizer@example.com",
            email="flow-organizer@example.com",
            password="pass12345",
            role="organizer",
        )
        self.other_organizer = User.objects.create_user(
            username="flow-other@example.com",
            email="flow-other@example.com",
            password="pass12345",
            role="organizer",
        )
        self.attendee = User.objects.create_user(
            username="flow-attendee@example.com",
            email="flow-attendee@example.com",
            password="pass12345",
            role="attendee",
        )
        self.second_attendee = User.objects.create_user(
            username="flow-second-attendee@example.com",
            email="flow-second-attendee@example.com",
            password="pass12345",
            role="attendee",
        )
        self.admin = User.objects.create_superuser(
            username="flow-admin",
            email="flow-admin@example.com",
            password="pass12345",
        )

    def test_organizer_can_complete_event_track_session_publish_flow(self):
        self.client.login(username="flow-organizer@example.com", password="pass12345")

        response = self.client.get(reverse("events:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "My Events")

        response = self.client.post(
            reverse("events:event_create"),
            {
                "title": "Full Flow Event",
                "description": "Full flow test event",
                "event_date": "2027-05-01",
                "start_time": "08:00",
                "end_time": "17:00",
                "location": "Brisbane Innovation Hub",
            },
        )
        self.assertRedirects(response, reverse("events:dashboard"))
        event = Event.objects.get(title="Full Flow Event")

        response = self.client.get(reverse("events:event_manage", args=[event.pk]))
        self.assertContains(response, "Add Track")
        self.assertNotContains(response, ">Order<")

        response = self.client.post(
            reverse("events:track_create", args=[event.pk]),
            {"name": "Main Flow Track", "description": "Main test track"},
        )
        self.assertRedirects(response, reverse("events:event_manage", args=[event.pk]))
        track = event.tracks.get(name="Main Flow Track")
        self.assertEqual(track.order, 1)

        response = self.client.post(
            reverse("events:session_create", args=[event.pk, track.pk]),
            {
                "title": "Flow Session",
                "description": "A scheduled test session",
                "speaker_name": "Jordan Flow",
                "start_time": "09:00",
                "end_time": "10:00",
                "capacity": 25,
            },
        )
        self.assertRedirects(response, reverse("events:event_manage", args=[event.pk]))
        session = track.sessions.get(title="Flow Session")

        response = self.client.post(reverse("events:event_publish", args=[event.pk]))
        event.refresh_from_db()
        self.assertRedirects(response, reverse("events:dashboard"))
        self.assertTrue(event.is_published)

        response = self.client.get(reverse("events:event_schedule", args=[event.pk]))
        self.assertContains(response, "Flow Session")
        self.assertContains(response, session.color_class)
        self.assertNotContains(response, "Unscheduled")

        response = self.client.get(reverse("events:event_registrations", args=[event.pk]))
        self.assertContains(response, "Registrations")

        response = self.client.get(reverse("events:public_event", args=[event.slug]))
        self.assertContains(response, "Flow Session")

    def test_attendee_can_browse_register_once_and_capacity_updates(self):
        event = Event.objects.create(
            organizer=self.organizer,
            title="Attendee Flow Event",
            event_date="2027-06-01",
            start_time=time(8, 0),
            end_time=time(17, 0),
            is_published=True,
        )
        track = Track.objects.create(event=event, name="Attendee Track", order=1)
        session = Session.objects.create(
            track=track,
            title="Attendee Flow Session",
            start_time=time(9, 0),
            end_time=time(10, 0),
            capacity=2,
        )

        response = self.client.get(reverse("events:browse"))
        self.assertContains(response, "Attendee Flow Event")
        self.assertContains(response, "event-card")

        response = self.client.get(reverse("events:event_register", args=[event.slug]))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response["Location"])

        self.client.login(username="flow-attendee@example.com", password="pass12345")
        response = self.client.post(
            reverse("events:event_register", args=[event.slug]),
            {"sessions": [session.pk]},
        )
        self.assertRedirects(response, reverse("events:public_event", args=[event.slug]))
        self.assertEqual(Registration.objects.filter(event=event, attendee=self.attendee).count(), 1)
        self.assertEqual(session.confirmed_registration_count, 1)

        response = self.client.post(
            reverse("events:event_register", args=[event.slug]),
            {"sessions": [session.pk]},
        )
        self.assertRedirects(response, reverse("events:public_event", args=[event.slug]))
        self.assertEqual(Registration.objects.filter(event=event, attendee=self.attendee).count(), 1)

        self.client.logout()
        self.client.login(username="flow-organizer@example.com", password="pass12345")
        response = self.client.get(reverse("events:event_registrations", args=[event.pk]))
        self.assertContains(response, "flow-attendee@example.com")
        self.assertContains(response, "Attendee Flow Session")
        self.assertContains(response, "Confirmed")
        self.assertNotContains(response, "Session Capacity")

    def test_logout_and_repeated_endpoint_calls_are_safe(self):
        event = Event.objects.create(
            organizer=self.organizer,
            title="Security Flow Event",
            event_date="2027-07-01",
            is_published=True,
        )
        track = Track.objects.create(event=event, name="Security Track", order=1)
        session = Session.objects.create(
            track=track,
            title="Security Session",
            start_time=time(9, 0),
            end_time=time(10, 0),
            capacity=1,
        )

        public_urls = [
            reverse("landing"),
            reverse("events:browse"),
            reverse("events:public_event", args=[event.slug]),
        ]
        for _ in range(5):
            for url in public_urls:
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

        self.client.login(username="flow-attendee@example.com", password="pass12345")
        response = self.client.get(reverse("events:dashboard"))
        self.assertRedirects(response, reverse("events:browse"))

        for _ in range(3):
            response = self.client.post(reverse("accounts:logout"))
            self.assertRedirects(response, reverse("landing"))

        response = self.client.get(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 405)

        response = self.client.get(reverse("events:dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response["Location"])

        self.client.login(username="flow-second-attendee@example.com", password="pass12345")
        for _ in range(3):
            response = self.client.post(reverse("events:event_delete", args=[event.pk]))
            self.assertRedirects(response, reverse("events:browse"))
            self.assertTrue(Event.objects.filter(pk=event.pk).exists())

        self.client.logout()
        self.client.login(username="flow-other@example.com", password="pass12345")
        protected_owner_urls = [
            reverse("events:event_manage", args=[event.pk]),
            reverse("events:event_schedule", args=[event.pk]),
            reverse("events:event_registrations", args=[event.pk]),
        ]
        for url in protected_owner_urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 404)

        response = self.client.post(reverse("events:event_publish", args=[event.pk]))
        event.refresh_from_db()
        self.assertEqual(response.status_code, 404)
        self.assertTrue(event.is_published)
        self.assertEqual(session.confirmed_registration_count, 0)

    def test_admin_account_can_reach_admin_and_is_redirected_from_app_login(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "email": "flow-admin@example.com",
                "password": "pass12345",
            },
        )
        self.assertRedirects(response, reverse("admin:index"), fetch_redirect_response=False)

        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 200)


class ModelBusinessRuleTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.organizer = User.objects.create_user(
            username="model-owner@example.com",
            email="model-owner@example.com",
            password="pass12345",
            role="organizer",
        )
        self.attendee = User.objects.create_user(
            username="model-attendee@example.com",
            email="model-attendee@example.com",
            password="pass12345",
            role="attendee",
        )
        self.second_attendee = User.objects.create_user(
            username="model-second-attendee@example.com",
            email="model-second-attendee@example.com",
            password="pass12345",
            role="attendee",
        )
        self.event = Event.objects.create(
            organizer=self.organizer,
            title="Model Rule Event",
            event_date="2027-02-01",
        )
        self.other_event = Event.objects.create(
            organizer=self.organizer,
            title="Other Model Rule Event",
            event_date="2027-03-01",
        )

    def make_time(self, hour, minute=0):
        return time(hour, minute)

    def test_track_model_limits_events_to_four_tracks(self):
        for order in range(1, 5):
            Track.objects.create(
                event=self.event,
                name=f"Track {order}",
                order=order,
            )

        extra_track = Track(event=self.event, name="Track 5", order=5)

        with self.assertRaises(ValidationError):
            extra_track.full_clean()

    def test_session_model_blocks_overlap_only_inside_same_track(self):
        main_track = Track.objects.create(event=self.event, name="Main", order=1)
        second_track = Track.objects.create(event=self.event, name="Second", order=2)
        Session.objects.create(
            track=main_track,
            title="Existing Session",
            start_time=self.make_time(9),
            end_time=self.make_time(10),
            capacity=10,
        )

        overlapping_session = Session(
            track=main_track,
            title="Overlap",
            start_time=self.make_time(9, 30),
            end_time=self.make_time(10, 30),
            capacity=10,
        )
        parallel_session = Session(
            track=second_track,
            title="Parallel Allowed",
            start_time=self.make_time(9, 30),
            end_time=self.make_time(10, 30),
            capacity=10,
        )

        with self.assertRaises(ValidationError):
            overlapping_session.full_clean()

        parallel_session.full_clean()

    def test_session_display_title_hides_repeated_track_prefix(self):
        track = Track.objects.create(event=self.event, name="Debate Strategy", order=1)
        prefixed_session = Session.objects.create(
            track=track,
            title="Debate Strategy: Opening Briefing",
            start_time=self.make_time(9),
            end_time=self.make_time(10),
            capacity=10,
        )
        normal_session = Session.objects.create(
            track=track,
            title="Panel Discussion",
            start_time=self.make_time(10),
            end_time=self.make_time(11),
            capacity=10,
        )

        self.assertEqual(prefixed_session.display_title, "Opening Briefing")
        self.assertEqual(normal_session.display_title, "Panel Discussion")

    def test_event_and_session_times_must_use_half_hour_slots(self):
        invalid_event = Event(
            organizer=self.organizer,
            title="Invalid Slot Event",
            event_date="2027-04-01",
            start_time=time(7, 29),
            end_time=time(17, 0),
        )

        with self.assertRaises(ValidationError):
            invalid_event.full_clean()

        track = Track.objects.create(event=self.event, name="Main", order=1)
        invalid_session = Session(
            track=track,
            title="Invalid Slot Session",
            start_time=time(9, 29),
            end_time=time(10, 30),
            capacity=10,
        )

        with self.assertRaises(ValidationError):
            invalid_session.full_clean()

    def test_session_model_requires_minimum_duration_and_event_bounds(self):
        track = Track.objects.create(event=self.event, name="Main", order=1)
        short_session = Session(
            track=track,
            title="Too Short",
            start_time=time(9, 0),
            end_time=time(9, 30),
            capacity=10,
        )
        outside_event_session = Session(
            track=track,
            title="Outside Event Time",
            start_time=time(7, 0),
            end_time=time(8, 0),
            capacity=10,
        )

        with self.assertRaises(ValidationError):
            short_session.full_clean()

        with self.assertRaises(ValidationError):
            outside_event_session.full_clean()

    def test_session_color_class_uses_twenty_light_variants(self):
        track = Track.objects.create(event=self.event, name="Main", order=1)
        sessions = [
            Session.objects.create(
                track=track,
                title=f"Session {index}",
                start_time=None,
                end_time=None,
                capacity=10,
            )
            for index in range(21)
        ]

        first_twenty_colors = [session.color_class for session in sessions[:20]]

        self.assertEqual(len(set(first_twenty_colors)), 20)
        self.assertTrue(all(color.startswith("light-") for color in first_twenty_colors))
        self.assertEqual(sessions[0].color_class, sessions[20].color_class)

    def test_registration_model_requires_attendee_and_unique_event_attendee(self):
        organizer_registration = Registration(
            event=self.event,
            attendee=self.organizer,
        )

        with self.assertRaises(ValidationError):
            organizer_registration.full_clean()

        Registration.objects.create(event=self.event, attendee=self.attendee)

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Registration.objects.create(event=self.event, attendee=self.attendee)

    def test_registration_session_model_checks_event_and_capacity(self):
        track = Track.objects.create(event=self.event, name="Main", order=1)
        other_track = Track.objects.create(event=self.other_event, name="Other", order=1)
        session = Session.objects.create(
            track=track,
            title="Small Session",
            start_time=self.make_time(9),
            end_time=self.make_time(10),
            capacity=1,
        )
        other_event_session = Session.objects.create(
            track=other_track,
            title="Wrong Event Session",
            start_time=time(9, 0),
            end_time=time(10, 0),
            capacity=10,
        )
        first_registration = Registration.objects.create(
            event=self.event,
            attendee=self.attendee,
        )
        second_registration = Registration.objects.create(
            event=self.event,
            attendee=self.second_attendee,
        )
        RegistrationSession.objects.create(
            registration=first_registration,
            session=session,
        )

        wrong_event_selection = RegistrationSession(
            registration=second_registration,
            session=other_event_session,
        )
        full_session_selection = RegistrationSession(
            registration=second_registration,
            session=session,
        )

        with self.assertRaises(ValidationError):
            wrong_event_selection.full_clean()

        with self.assertRaises(ValidationError):
            full_session_selection.full_clean()
