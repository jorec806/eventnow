from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Max, Prefetch, Q
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from accounts.decorators import attendee_required, organizer_required
from registrations.forms import RegistrationForm
from registrations.models import Registration, RegistrationSession

from .ai import (
    get_ai_event_recommendation,
    get_ai_message_intent,
    get_ai_session_recommendation,
)
from .forms import EventForm, SessionForm, TrackForm
from .models import Event, Session, Track, minutes_to_time, time_to_minutes

AI_CHAT_HISTORY_SESSION_KEY = "ai_chat_history"
AI_CHAT_WELCOME_MESSAGE = (
    "Hi, I am your EventNow AI Assistant. I can explain events, recommend sessions "
    "from your interests, and guide you to registration or cancellation pages. "
    "You always confirm registrations and cancellations yourself."
)


def help_view(request):
    return render(
        request,
        "events/help.html",
    )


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
            blockers.append(
                f"Fix the schedule for '{session.title}' before publishing."
            )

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
        messages.success(request, "Your event has been created.")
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

    first_slot = min(
        time_to_minutes(session.start_time) for session in scheduled_sessions
    )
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
    search_query = request.GET.get("q", "").strip()
    events = Event.objects.filter(is_published=True)
    registered_event_ids = []

    if search_query:
        events = events.filter(
            Q(title__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(location__icontains=search_query)
            | Q(tracks__name__icontains=search_query)
            | Q(tracks__description__icontains=search_query)
            | Q(tracks__sessions__title__icontains=search_query)
            | Q(tracks__sessions__description__icontains=search_query)
            | Q(tracks__sessions__speaker_name__icontains=search_query)
        ).distinct()

    events = events.filter(event_date__gte=timezone.localdate())
    event_count = events.count()

    if request.user.is_authenticated and request.user.role == "attendee":
        registered_event_ids = Registration.objects.filter(
            attendee=request.user,
            status=Registration.STATUS_CONFIRMED,
        ).values_list("event_id", flat=True)

    return render(
        request,
        "events/browse.html",
        {
            "events": events.order_by("event_date", "start_time"),
            "registered_event_ids": registered_event_ids,
            "search_query": search_query,
            "event_count": event_count,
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


def get_assistant_event(event_slug):
    if not event_slug:
        return None

    return Event.objects.filter(slug=event_slug, is_published=True).first()


def get_assistant_registered_events(user):
    return (
        Registration.objects.filter(
            attendee=user,
            event__is_published=True,
            status=Registration.STATUS_CONFIRMED,
        )
        .select_related("event")
        .annotate(selected_session_count=Count("selected_sessions"))
        .order_by("event__event_date", "event__start_time")
    )


def get_assistant_registered_event_ids(user):
    if not user or not user.is_authenticated:
        return []

    return Registration.objects.filter(
        attendee=user,
        event__is_published=True,
        status=Registration.STATUS_CONFIRMED,
    ).values_list("event_id", flat=True)


def get_assistant_event_sessions(event):
    return Session.objects.filter(
        track__event=event,
        start_time__isnull=False,
        end_time__isnull=False,
    ).select_related("track")[:5]


def is_assistant_current_event_request(message):
    text = message.lower()
    current_event_phrases = [
        "current event",
        "this event",
        "this page",
        "these sessions",
        "this session",
        "here",
    ]

    for phrase in current_event_phrases:
        if phrase in text:
            return True

    return False


def does_event_match_assistant_preferences(event, message):
    tokens = get_assistant_search_tokens(message)
    if not event or not tokens:
        return False

    query = Q()
    for token in tokens:
        query = query | Q(title__icontains=token)
        query = query | Q(description__icontains=token)
        query = query | Q(location__icontains=token)
        query = query | Q(tracks__name__icontains=token)
        query = query | Q(tracks__description__icontains=token)
        query = query | Q(tracks__sessions__title__icontains=token)
        query = query | Q(tracks__sessions__description__icontains=token)
        query = query | Q(tracks__sessions__speaker_name__icontains=token)

    return Event.objects.filter(pk=event.pk).filter(query).exists()


def get_assistant_search_tokens(message):
    stop_words = [
        "about",
        "event",
        "events",
        "find",
        "help",
        "me",
        "my",
        "interested",
        "like",
        "please",
        "recommend",
        "session",
        "sessions",
        "show",
        "should",
        "the",
        "want",
        "what",
        "with",
    ]
    tokens = []

    for raw_word in message.lower().replace(",", " ").replace(".", " ").split():
        word = raw_word.strip()
        if len(word) < 3:
            continue
        if word in stop_words:
            continue
        if word not in tokens:
            tokens.append(word)

    return tokens


def get_assistant_published_event_candidates(message, user=None):
    tokens = get_assistant_search_tokens(message)
    events = Event.objects.filter(is_published=True)
    registered_event_ids = get_assistant_registered_event_ids(user)

    if registered_event_ids:
        events = events.exclude(pk__in=registered_event_ids)

    if tokens:
        query = Q()
        for token in tokens:
            query = query | Q(title__icontains=token)
            query = query | Q(description__icontains=token)
            query = query | Q(location__icontains=token)
            query = query | Q(tracks__name__icontains=token)
            query = query | Q(tracks__description__icontains=token)
            query = query | Q(tracks__sessions__title__icontains=token)
            query = query | Q(tracks__sessions__description__icontains=token)
            query = query | Q(tracks__sessions__speaker_name__icontains=token)

        events = events.filter(query)

    if not events.exists() and message.strip():
        events = Event.objects.filter(is_published=True)
        if registered_event_ids:
            events = events.exclude(pk__in=registered_event_ids)

        events = events.filter(
            Q(title__icontains=message)
            | Q(description__icontains=message)
            | Q(location__icontains=message)
            | Q(tracks__name__icontains=message)
            | Q(tracks__description__icontains=message)
            | Q(tracks__sessions__title__icontains=message)
            | Q(tracks__sessions__description__icontains=message)
            | Q(tracks__sessions__speaker_name__icontains=message)
        )

    if not events.exists() and message.strip():
        return []

    session_query = Session.objects.filter(
        start_time__isnull=False,
        end_time__isnull=False,
    )
    track_query = Track.objects.prefetch_related(
        Prefetch("sessions", queryset=session_query, to_attr="prefetched_sessions")
    )

    return list(
        events.distinct()
        .prefetch_related(
            Prefetch("tracks", queryset=track_query, to_attr="prefetched_tracks")
        )
        .order_by("event_date", "start_time")[:6]
    )


def get_assistant_published_events_for_ai(user=None):
    events = Event.objects.filter(is_published=True)
    registered_event_ids = get_assistant_registered_event_ids(user)

    if registered_event_ids:
        events = events.exclude(pk__in=registered_event_ids)

    session_query = Session.objects.filter(
        start_time__isnull=False,
        end_time__isnull=False,
    )
    track_query = Track.objects.prefetch_related(
        Prefetch("sessions", queryset=session_query, to_attr="prefetched_sessions")
    )

    return list(
        events.distinct()
        .prefetch_related(
            Prefetch("tracks", queryset=track_query, to_attr="prefetched_tracks")
        )
        .order_by("event_date", "start_time")[:40]
    )


def build_assistant_attendee_context(user):
    registrations = get_assistant_registered_events(user)[:5]
    if not registrations:
        return "The attendee has no active published event registrations."

    lines = [
        "The attendee is already registered for these events. "
        "Do not recommend these events again:"
    ]
    for registration in registrations:
        event = registration.event
        lines.append(
            f"- {event.title} on {event.event_date:%b %d, %Y} "
            f"with {registration.selected_session_count} selected sessions."
        )

    return "\n".join(lines)


def is_assistant_recommendation_request(text):
    recommendation_words = [
        "advanced",
        "beginner",
        "best",
        "choose",
        "find",
        "hands-on",
        "idea",
        "interested",
        "learn",
        "like",
        "looking",
        "practical",
        "recommend",
        "suggest",
        "want",
    ]

    for word in recommendation_words:
        if word in text:
            return True

    return False


def has_assistant_recommendation_preferences(message):
    cleaned_message = message.lower().strip()
    generic_messages = [
        "",
        "recommend",
        "recommend event",
        "recommend events",
        "recommend session",
        "recommend sessions",
        "help me find an event",
        "help me find events",
        "what should i attend",
        "what should i attend?",
    ]

    if cleaned_message in generic_messages:
        return False

    tokens = get_assistant_search_tokens(message)
    if tokens:
        vague_tokens = [
            "bored",
            "cool",
            "fun",
            "interesting",
            "nice",
            "something",
        ]
        for token in tokens:
            if token not in vague_tokens:
                return True
        return False

    preference_words = [
        "ai",
        "art",
        "beginner",
        "business",
        "cloud",
        "coding",
        "cooking",
        "cyber",
        "data",
        "design",
        "django",
        "food",
        "game",
        "hardware",
        "linux",
        "music",
        "opening",
        "practical",
        "programming",
        "keynote",
        "keynotes",
        "robot",
        "sales",
        "security",
        "startup",
        "web",
    ]

    for word in preference_words:
        if word in cleaned_message:
            return True

    return False


def build_assistant_preference_question(event=None):
    if event:
        reply = (
            f"I can recommend sessions for {event.title}, but I need your interests first. "
            "Tell me what you are looking for, for example: beginner-friendly talks, "
            "hands-on workshops, cloud, cybersecurity, business, AI, or web development."
        )
    else:
        reply = (
            "I can recommend events, but I need your interests first. "
            "Tell me a topic or goal, for example: music, art, cooking, Linux, cybersecurity, "
            "AI, robotics, game development, sales, business analytics, or beginner-friendly programming."
        )

    return {"reply": reply}


def build_assistant_capabilities_response():
    return {
        "reply": (
            "Thanks for asking! I can do the following:"
            "\n- Explain published EventNow events using current event data."
            "\n- Summarise the events you are registered for."
            "\n- Show your selected schedule from the database."
            "\n- List sessions for the event you are viewing."
            "\n- Guide you through registration or cancellation."
            "\n- Use AI to recommend events or sessions from your preferences."
        )
    }


def build_assistant_command_response(user, message, command, event):
    text = f"{command} {message}".lower()

    if not command:
        if "capabilities" in text or "what can you do" in text:
            return build_assistant_capabilities_response()
        return None

    if "capabilities" in text or "what can you do" in text:
        return build_assistant_capabilities_response()

    if "cancel" in text:
        return build_assistant_cancel_response(user)

    if "schedule" in text and ("my" in text or "show" in text or "list" in text):
        return build_assistant_schedule_response(user)

    if "my event" in text or "registered" in text:
        return build_assistant_registered_events_response(user)

    if "register" in text or "join" in text or "sign up" in text:
        return build_assistant_register_response(event)

    if "help" in text:
        return build_assistant_capabilities_response()

    if "recommend" in text:
        return build_assistant_session_response(user, event, message)

    return None


def get_fallback_assistant_intent(message, event):
    text = message.lower()

    if "cancel" in text:
        return {"intent": "cancel_guidance", "preferences": ""}

    if "schedule" in text and ("my" in text or "show" in text or "list" in text):
        return {"intent": "my_schedule", "preferences": ""}

    if "my event" in text or "registered" in text:
        return {"intent": "my_events", "preferences": ""}

    if "register" in text or "join" in text or "sign up" in text:
        return {"intent": "register_guidance", "preferences": ""}

    if "help" in text or "capabilities" in text or "what can you do" in text:
        return {"intent": "out_of_scope", "preferences": ""}

    if (
        "event" in text
        and "session" not in text
        and is_assistant_recommendation_request(text)
    ):
        if not has_assistant_recommendation_preferences(message):
            return {"intent": "ask_preferences", "preferences": ""}
        return {"intent": "recommend_events", "preferences": message}

    if "session" in text or is_assistant_recommendation_request(text):
        if not has_assistant_recommendation_preferences(message):
            return {"intent": "ask_preferences", "preferences": ""}
        if event:
            return {"intent": "recommend_sessions", "preferences": message}
        return {"intent": "recommend_events", "preferences": message}

    return {"intent": "out_of_scope", "preferences": ""}


def build_assistant_intent_response(user, message, event, intent_data):
    intent = intent_data.get("intent", "out_of_scope")
    preferences = intent_data.get("preferences", "") or message

    if intent == "ask_preferences":
        return build_assistant_preference_question()

    if intent == "recommend_events":
        if not has_assistant_recommendation_preferences(preferences):
            return build_assistant_preference_question()
        return build_assistant_event_recommendation_response(user, preferences)

    if intent == "recommend_sessions":
        if not event:
            if not has_assistant_recommendation_preferences(preferences):
                return build_assistant_preference_question()
            return build_assistant_event_recommendation_response(user, preferences)

        if not is_assistant_current_event_request(message):
            if not does_event_match_assistant_preferences(event, preferences):
                return build_assistant_event_recommendation_response(user, preferences)

        return build_assistant_session_response(user, event, preferences)

    if intent == "explain_recommendation":
        if event:
            return build_assistant_session_response(user, event, preferences)
        if has_assistant_recommendation_preferences(preferences):
            return build_assistant_event_recommendation_response(user, preferences)
        return build_assistant_preference_question()

    if intent == "no_match":
        return {
            "reply": (
                "I could not find a published EventNow event that matches those interests. "
                "Try another topic such as music, art, cooking, Linux, cybersecurity, AI, "
                "robotics, game development, sales, or business analytics."
            ),
            "action_label": "Browse events",
            "action_url": reverse("events:browse"),
        }

    if intent == "my_events":
        return build_assistant_registered_events_response(user)

    if intent == "my_schedule":
        return build_assistant_schedule_response(user)

    if intent == "register_guidance":
        return build_assistant_register_response(event)

    if intent == "cancel_guidance":
        return build_assistant_cancel_response(user)

    return {
        "reply": (
            "Sorry, this is beyond my EventNow scope. Try asking about events, "
            "sessions, registration, cancellation, or your schedule."
        )
    }


def build_assistant_response(user, message, command, event):
    command_response = build_assistant_command_response(user, message, command, event)
    if command_response:
        return command_response

    intent_data = get_ai_message_intent(message, has_current_event=bool(event))
    if not intent_data:
        intent_data = get_fallback_assistant_intent(message, event)

    return build_assistant_intent_response(user, message, event, intent_data)


def build_assistant_session_response(user, event, message):
    if not has_assistant_recommendation_preferences(message):
        return build_assistant_preference_question(event)

    if not event:
        return build_assistant_event_recommendation_response(user, message)

    sessions = list(get_assistant_event_sessions(event))
    if not sessions:
        return {
            "reply": (
                f"{event.title} does not have scheduled sessions yet. "
                "Check the event again after the organiser adds sessions."
            )
        }

    ai_reply = get_ai_session_recommendation(event, sessions, message)
    if ai_reply:
        return {
            "reply": ai_reply,
            "action_label": "Register for sessions",
            "action_url": reverse("events:event_register", args=[event.slug]),
        }

    reply = f"Here are sessions to review in {event.title}:"
    for session in sessions:
        speaker = session.speaker_name or "Speaker TBA"
        reply += (
            f"\n- {session.start_time:%H:%M} {session.display_title} "
            f"({session.track.name}) with {speaker}. "
            f"{session.remaining_capacity} spots left."
        )

    return {
        "reply": reply,
        "action_label": "Register for sessions",
        "action_url": reverse("events:event_register", args=[event.slug]),
    }


def build_assistant_event_recommendation_response(user, message):
    candidate_events = get_assistant_published_events_for_ai(user)
    if not candidate_events:
        return {
            "reply": (
                "I could not find any published EventNow events available to recommend right now."
            ),
            "action_label": "Browse events",
            "action_url": reverse("events:browse"),
        }

    attendee_context = build_assistant_attendee_context(user)
    ai_reply = get_ai_event_recommendation(candidate_events, attendee_context, message)
    if ai_reply:
        return {
            "reply": ai_reply,
            "action_label": "Browse events",
            "action_url": reverse("events:browse"),
        }

    candidate_events = get_assistant_published_event_candidates(message, user)
    if not candidate_events:
        return {
            "reply": (
                "I could not find a published EventNow event that matches those interests. "
                "Try another topic such as music, art, cooking, Linux, cybersecurity, AI, "
                "robotics, game development, sales, or business analytics."
            ),
            "action_label": "Browse events",
            "action_url": reverse("events:browse"),
        }

    reply = "Here are published events that may match your interests:"
    for event in candidate_events[:3]:
        reply += (
            f"\n- {event.title} on {event.event_date:%b %d, %Y} "
            f"at {event.location or 'location TBA'}."
        )

    reply += "\nOpen an event to review its sessions and register."
    return {
        "reply": reply,
        "action_label": "Browse events",
        "action_url": reverse("events:browse"),
    }


def build_assistant_register_response(event):
    if not event:
        return {
            "reply": (
                "To register to an event, choose a published event from Browse Events, open it, "
                "and select Register for Sessions."
            ),
            "action_label": "Browse events",
            "action_url": reverse("events:browse"),
        }

    return {
        "reply": (
            f"You can register to {event.title} by opening the registration page, "
            "selecting the sessions you want, and submitting the form. EventNow will "
            "check capacity and schedule clashes before saving."
        ),
        "action_label": "Register for sessions",
        "action_url": reverse("events:event_register", args=[event.slug]),
    }


def build_assistant_cancel_response(user):
    registrations = get_assistant_registered_events(user)
    if not registrations.exists():
        return {
            "reply": (
                "You do not have any active published event registrations to cancel right now."
            ),
            "action_label": "Browse events",
            "action_url": reverse("events:browse"),
        }

    reply = "To cancel, go to My Events and use the Cancel registration button. Your active events are:"
    for registration in registrations[:4]:
        reply += f"\n- {registration.event.title}"

    return {
        "reply": reply,
        "action_label": "Open My Events",
        "action_url": reverse("events:attendee_events"),
    }


def build_assistant_schedule_response(user):
    registrations = (
        Registration.objects.filter(
            attendee=user,
            event__is_published=True,
            status=Registration.STATUS_CONFIRMED,
        )
        .select_related("event")
        .prefetch_related("selected_sessions__session__track")
        .order_by("event__event_date", "event__start_time")
    )

    if not registrations.exists():
        return {
            "reply": "You do not have a registered schedule yet.",
            "action_label": "Browse events",
            "action_url": reverse("events:browse"),
        }

    reply = "Here is your current EventNow schedule:"
    for registration in registrations[:3]:
        event = registration.event
        reply += f"\n\n{event.title} — {event.event_date:%b %d, %Y}:"
        selected_sessions = registration.selected_sessions.all()
        if not selected_sessions:
            reply += "\n- No sessions selected yet."
            continue

        for selected_session in selected_sessions[:5]:
            session = selected_session.session
            reply += (
                f"\n- {session.start_time:%H:%M}-{session.end_time:%H:%M}: "
                f"{session.display_title} ({session.track.name})"
            )

    return {
        "reply": reply,
        "action_label": "Open My Events",
        "action_url": reverse("events:attendee_events"),
    }


def build_assistant_registered_events_response(user):
    registrations = get_assistant_registered_events(user)
    if not registrations.exists():
        return {
            "reply": "You are not registered for any published events yet.",
            "action_label": "Browse events",
            "action_url": reverse("events:browse"),
        }

    reply = "You are registered for:"
    for registration in registrations[:4]:
        event = registration.event
        session_word = "session"
        if registration.selected_session_count != 1:
            session_word = "sessions"
        reply += (
            f"\n- {event.title} on {event.event_date:%b %d, %Y} "
            f"with {registration.selected_session_count} selected {session_word}."
        )

    return {
        "reply": reply,
        "action_label": "Open My Events",
        "action_url": reverse("events:attendee_events"),
    }


def get_ai_chat_history(request):
    return request.session.get(AI_CHAT_HISTORY_SESSION_KEY, [])


def save_ai_chat_history(request, history):
    request.session[AI_CHAT_HISTORY_SESSION_KEY] = history[-20:]
    request.session.modified = True


def append_ai_chat_message(request, role, message, action_label=None, action_url=None):
    history = get_ai_chat_history(request)
    history.append(
        {
            "role": role,
            "message": message,
            "action_label": action_label or "",
            "action_url": action_url or "",
        }
    )
    save_ai_chat_history(request, history)


@attendee_required
def ai_assistant_message_view(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    message = request.POST.get("message", "").strip()
    command = request.POST.get("command", "").strip()
    event_slug = request.POST.get("event_slug", "").strip()

    if len(message) > 240:
        message = message[:240]

    event = get_assistant_event(event_slug)
    response_data = build_assistant_response(request.user, message, command, event)
    user_message = message or command or "Assistant request"

    append_ai_chat_message(request, "user", user_message)
    append_ai_chat_message(
        request,
        "assistant",
        response_data["reply"],
        response_data.get("action_label"),
        response_data.get("action_url"),
    )

    return render(
        request,
        "events/partials/_ai_chat_exchange.html",
        {
            "user_message": user_message,
            "reply": response_data["reply"],
            "action_label": response_data.get("action_label"),
            "action_url": response_data.get("action_url"),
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
        Prefetch(
            "sessions", queryset=scheduled_session_query, to_attr="scheduled_sessions"
        )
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

    if (
        existing_registration
        and existing_registration.status == Registration.STATUS_CONFIRMED
    ):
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
