from datetime import time

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from registrations.models import Registration, RegistrationSession

from .models import Event, Session, Track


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
                "location": "UQ",
            },
        )

        self.assertRedirects(response, reverse("events:dashboard"))
        event = Event.objects.get(title="Created Event")
        self.assertEqual(event.organizer, self.organizer)

        response = self.client.get(reverse("events:dashboard"))
        self.assertContains(response, "Created Event")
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
        self.assertContains(response, reverse("events:public_event", args=[self.event.slug]))
        self.assertNotContains(response, "Draft Conference")

        response = self.client.get(reverse("events:public_event", args=[self.event.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Opening Session")
        self.assertContains(response, "2/2 spots")

        response = self.client.get(reverse("events:public_event", args=[self.draft_event.slug]))
        self.assertEqual(response.status_code, 404)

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

    def test_registration_manager_shows_attendees_sessions_and_capacity(self):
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
        self.assertContains(response, "1/3 confirmed")
        self.assertContains(response, "2 left")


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
