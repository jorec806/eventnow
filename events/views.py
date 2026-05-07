from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Max, Prefetch
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import attendee_required, organizer_required
from registrations.forms import RegistrationForm
from registrations.models import Registration, RegistrationSession

from .forms import EventForm, SessionForm, TrackForm
from .models import Event, Session, Track, minutes_to_time, time_to_minutes


def get_event_publish_blockers(event):
    tracks = list(event.tracks.prefetch_related("sessions"))
    if not tracks:
        return ["Add at least one track before publishing this event."]

    sessions = [session for track in tracks for session in track.sessions.all()]
    if not sessions:
        return ["Add at least one session before publishing this event."]

    blockers = []
    for session in sessions:
        try:
            session.full_clean()
        except ValidationError:
            blockers.append(f"Fix the schedule for '{session.title}' before publishing.")

    return blockers


@organizer_required
def dashboard_view(request):
    events = Event.objects.filter(organizer=request.user).annotate(
        track_count=Count("tracks", distinct=True),
        session_count=Count("tracks__sessions", distinct=True),
    )
    return render(request, "events/dashboard.html", {"events": events})


@organizer_required
def event_create_view(request):
    form = EventForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        event = form.save(commit=False)
        event.organizer = request.user
        event.save()
        messages.success(request, "Event created successfully.")
        return redirect("events:dashboard")

    return render(
        request,
        "events/event_form.html",
        {
            "form": form,
            "page_title": "Create Event",
            "submit_label": "Create Event",
        },
    )


@organizer_required
def event_edit_view(request, pk):
    event = get_object_or_404(Event, pk=pk, organizer=request.user)
    form = EventForm(request.POST or None, instance=event)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Event updated successfully.")
        return redirect("events:dashboard")

    return render(
        request,
        "events/event_form.html",
        {
            "form": form,
            "page_title": "Edit Event",
            "submit_label": "Save Changes",
        },
    )


@organizer_required
def event_publish_view(request, pk):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    event = get_object_or_404(Event, pk=pk, organizer=request.user)

    if not event.is_published:
        blockers = get_event_publish_blockers(event)
        if blockers:
            for blocker in blockers:
                messages.error(request, blocker)
            return redirect("events:event_manage", pk=event.pk)

    event.is_published = not event.is_published
    event.save()

    if event.is_published:
        messages.success(request, "Event published successfully.")
    else:
        messages.success(request, "Event moved back to draft.")

    return redirect("events:dashboard")


@organizer_required
def event_delete_view(request, pk):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    event = get_object_or_404(Event, pk=pk, organizer=request.user)
    event.delete()
    messages.success(request, "Event deleted successfully.")
    return redirect("events:dashboard")


def get_owned_event(request, pk):
    return get_object_or_404(Event, pk=pk, organizer=request.user)


def get_owned_track(request, event_pk, track_pk):
    return get_object_or_404(
        Track,
        pk=track_pk,
        event_id=event_pk,
        event__organizer=request.user,
    )


def get_owned_session(request, event_pk, session_pk):
    return get_object_or_404(
        Session,
        pk=session_pk,
        track__event_id=event_pk,
        track__event__organizer=request.user,
    )


def render_event_manager(request, event, track_form=None):
    tracks = event.tracks.prefetch_related("sessions")
    return render(
        request,
        "events/event_manager.html",
        {
            "event": event,
            "tracks": tracks,
            "track_form": track_form or TrackForm(event=event),
        },
    )


def build_schedule_rows(tracks):
    scheduled_sessions = [
        session
        for track in tracks
        for session in track.sessions.all()
        if session.start_time and session.end_time
    ]

    if not scheduled_sessions:
        return []

    first_slot = min(time_to_minutes(session.start_time) for session in scheduled_sessions)
    last_slot = max(time_to_minutes(session.end_time) for session in scheduled_sessions)

    rows = []
    current_slot = first_slot

    while current_slot < last_slot:
        cells = []
        for track in tracks:
            starting_session = None

            for session in track.sessions.all():
                if not session.start_time or not session.end_time:
                    continue
                session_start = time_to_minutes(session.start_time)
                session_end = time_to_minutes(session.end_time)
                if session_start <= current_slot < session_end:
                    starting_session = session
                    break

            cells.append(
                {
                    "track": track,
                    "session": starting_session,
                }
            )

        rows.append(
            {
                "start_time": minutes_to_time(current_slot),
                "end_time": minutes_to_time(current_slot + 30),
                "cells": cells,
            }
        )
        current_slot += 30

    return rows


@organizer_required
def event_manage_view(request, pk):
    event = get_owned_event(request, pk)
    return render_event_manager(request, event)


@organizer_required
def event_schedule_view(request, pk):
    event = get_owned_event(request, pk)
    tracks = list(event.tracks.prefetch_related("sessions"))
    schedule_rows = build_schedule_rows(tracks)

    return render(
        request,
        "events/schedule_view.html",
        {
            "event": event,
            "tracks": tracks,
            "schedule_rows": schedule_rows,
        },
    )


@organizer_required
def event_registrations_view(request, pk):
    event = get_owned_event(request, pk)
    registrations = event.registrations.select_related("attendee").prefetch_related(
        "selected_sessions__session__track",
    )
    sessions = Session.objects.filter(track__event=event).select_related("track")

    most_popular = None
    for session in sessions:
        confirmed_count = session.confirmed_registration_count

        if not most_popular or confirmed_count > most_popular["confirmed_count"]:
            most_popular = {
                "session": session,
                "confirmed_count": confirmed_count,
            }

    confirmed_registrations = registrations.filter(
        status=Registration.STATUS_CONFIRMED,
    ).count()

    return render(
        request,
        "registrations/registration_manager.html",
        {
            "event": event,
            "registrations": registrations,
            "confirmed_registrations": confirmed_registrations,
            "most_popular": most_popular,
        },
    )


@organizer_required
def track_create_view(request, pk):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    event = get_owned_event(request, pk)
    form = TrackForm(request.POST, event=event)

    if form.is_valid():
        track = form.save(commit=False)
        track.event = event
        last_order = event.tracks.aggregate(Max("order"))["order__max"] or 0
        track.order = last_order + 1
        track.save()
        messages.success(request, "Track created successfully.")
        return redirect("events:event_manage", pk=event.pk)

    return render_event_manager(request, event, track_form=form)


@organizer_required
def track_edit_view(request, event_pk, track_pk):
    track = get_owned_track(request, event_pk, track_pk)
    form = TrackForm(request.POST or None, instance=track, event=track.event)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Track updated successfully.")
        return redirect("events:event_manage", pk=track.event.pk)

    return render(
        request,
        "events/track_form.html",
        {
            "event": track.event,
            "track": track,
            "form": form,
            "page_title": "Edit Track",
            "submit_label": "Save Changes",
        },
    )


@organizer_required
def track_delete_view(request, event_pk, track_pk):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    track = get_owned_track(request, event_pk, track_pk)
    event_pk = track.event.pk
    track.delete()
    messages.success(request, "Track deleted successfully.")
    return redirect("events:event_manage", pk=event_pk)


@organizer_required
def session_create_view(request, event_pk, track_pk):
    track = get_owned_track(request, event_pk, track_pk)
    form = SessionForm(request.POST or None, track=track)

    if request.method == "POST" and form.is_valid():
        session = form.save(commit=False)
        session.track = track
        session.save()
        messages.success(request, "Session created successfully.")
        return redirect("events:event_manage", pk=track.event.pk)

    return render(
        request,
        "events/session_form.html",
        {
            "event": track.event,
            "track": track,
            "form": form,
            "page_title": "Create Session",
            "submit_label": "Create Session",
        },
    )


@organizer_required
def session_edit_view(request, event_pk, session_pk):
    session = get_owned_session(request, event_pk, session_pk)
    form = SessionForm(request.POST or None, instance=session, track=session.track)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Session updated successfully.")
        return redirect("events:event_manage", pk=session.track.event.pk)

    return render(
        request,
        "events/session_form.html",
        {
            "event": session.track.event,
            "track": session.track,
            "session": session,
            "form": form,
            "page_title": "Edit Session",
            "submit_label": "Save Changes",
        },
    )


@organizer_required
def session_delete_view(request, event_pk, session_pk):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    session = get_owned_session(request, event_pk, session_pk)
    event_pk = session.track.event.pk
    session.delete()
    messages.success(request, "Session deleted successfully.")
    return redirect("events:event_manage", pk=event_pk)


def browse_view(request):
    events = Event.objects.filter(is_published=True)
    registered_event_ids = []

    if request.user.is_authenticated and request.user.role == "attendee":
        registered_event_ids = Registration.objects.filter(
            attendee=request.user,
            status=Registration.STATUS_CONFIRMED,
        ).values_list("event_id", flat=True)

    return render(
        request,
        "events/browse.html",
        {
            "events": events,
            "registered_event_ids": registered_event_ids,
        },
    )


@attendee_required
def attendee_events_view(request):
    registrations = (
        Registration.objects.filter(
            attendee=request.user,
            event__is_published=True,
            status=Registration.STATUS_CONFIRMED,
        )
        .select_related("event")
        .prefetch_related("selected_sessions__session")
    )

    return render(
        request,
        "events/attendee_events.html",
        {
            "registrations": registrations,
        },
    )


def public_event_view(request, slug):
    event = get_object_or_404(Event, slug=slug, is_published=True)
    attendee_registration = None
    scheduled_session_query = Session.objects.filter(
        start_time__isnull=False,
        end_time__isnull=False,
    )
    tracks = event.tracks.prefetch_related(
        Prefetch("sessions", queryset=scheduled_session_query, to_attr="scheduled_sessions")
    )

    if request.user.is_authenticated and request.user.role == "attendee":
        attendee_registration = Registration.objects.filter(
            event=event,
            attendee=request.user,
            status=Registration.STATUS_CONFIRMED,
        ).first()

    return render(
        request,
        "events/public_event.html",
        {
            "event": event,
            "tracks": tracks,
            "attendee_registration": attendee_registration,
        },
    )


@attendee_required
def attendee_schedule_view(request, slug):
    event = get_object_or_404(Event, slug=slug)

    if not event.is_published:
        messages.error(request, "This event is no longer available.")
        return redirect("events:attendee_events")

    registration = Registration.objects.filter(
        event=event,
        attendee=request.user,
        status=Registration.STATUS_CONFIRMED,
    ).first()

    if not registration:
        messages.info(request, "Register for the event before viewing your schedule.")
        return redirect("events:event_register", slug=event.slug)

    selected_sessions = Session.objects.filter(
        registration_sessions__registration=registration,
    ).select_related("track")

    return render(
        request,
        "events/attendee_schedule.html",
        {
            "event": event,
            "registration": registration,
            "selected_sessions": selected_sessions,
        },
    )


@attendee_required
def event_register_view(request, slug):
    event = get_object_or_404(Event, slug=slug, is_published=True)
    tracks = list(event.tracks.prefetch_related("sessions"))
    schedule_rows = build_schedule_rows(tracks)
    existing_registration = Registration.objects.filter(
        event=event,
        attendee=request.user,
    ).first()

    if existing_registration and existing_registration.status == Registration.STATUS_CONFIRMED:
        messages.info(request, "You are already registered for this event.")
        return redirect("events:public_event", slug=event.slug)

    form = RegistrationForm(request.POST or None, event=event)
    scheduled_sessions = form.fields["sessions"].queryset
    selected_session_ids = []

    if request.method == "POST":
        selected_session_ids = request.POST.getlist("sessions")

    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            if existing_registration:
                registration = existing_registration
                registration.status = Registration.STATUS_CONFIRMED
                registration.selected_sessions.all().delete()
            else:
                registration = Registration(event=event, attendee=request.user)

            registration.full_clean()
            registration.save()

            for session in form.cleaned_data["sessions"]:
                selected_session = RegistrationSession(
                    registration=registration,
                    session=session,
                )
                selected_session.full_clean()
                selected_session.save()

        messages.success(request, "Your registration has been confirmed.")
        return redirect("events:public_event", slug=event.slug)

    return render(
        request,
        "registrations/attendee_form.html",
        {
            "event": event,
            "form": form,
            "scheduled_sessions": scheduled_sessions,
            "selected_session_ids": selected_session_ids,
            "tracks": tracks,
            "schedule_rows": schedule_rows,
        },
    )


@attendee_required
def cancel_registration_view(request, slug):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    event = get_object_or_404(Event, slug=slug)
    registration = Registration.objects.filter(
        event=event,
        attendee=request.user,
        status=Registration.STATUS_CONFIRMED,
    ).first()

    if not registration:
        messages.info(request, "You do not have an active registration for this event.")
        return redirect("events:attendee_events")

    registration.status = Registration.STATUS_CANCELLED
    registration.save()
    messages.success(request, "Your registration has been cancelled.")
    return redirect("events:attendee_events")
