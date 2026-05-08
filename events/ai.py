import json
import urllib.error
import urllib.request

from django.conf import settings

OPENAI_CHAT_COMPLETIONS_URL = "https://api.openai.com/v1/chat/completions"
ALLOWED_ASSISTANT_INTENTS = [
    "ask_preferences",
    "recommend_events",
    "recommend_sessions",
    "explain_recommendation",
    "no_match",
    "my_events",
    "my_schedule",
    "register_guidance",
    "cancel_guidance",
    "out_of_scope",
]


def build_session_context(event, sessions):
    lines = [
        f"Event: {event.title}",
        f"Date: {event.event_date}",
        f"Time: {event.start_time:%H:%M} - {event.end_time:%H:%M}",
        f"Location: {event.location or 'Not specified'}",
        "",
        "Available sessions:",
    ]

    for session in sessions:
        speaker = session.speaker_name or "Speaker TBA"
        description = session.description or "No description provided."
        lines.append(
            f"- {session.display_title} | Track: {session.track.name} | "
            f"Time: {session.start_time:%H:%M}-{session.end_time:%H:%M} | "
            f"Speaker: {speaker} | Spots left: {session.remaining_capacity} | "
            f"Description: {description}"
        )

    return "\n".join(lines)


def build_recommendation_messages(event, sessions, attendee_message):
    session_context = build_session_context(event, sessions)
    user_preferences = attendee_message or "The attendee did not provide detailed preferences."

    developer_message = (
        "You are the EventNow AI Session Assistant. "
        "Recommend sessions only from the provided EventNow event data. "
        "Do not invent sessions, speakers, times, tracks, capacities, or links. "
        "Keep the answer concise and practical. "
        "Explain each recommendation using the attendee's stated preferences. "
        "If the attendee asks for beginner, advanced, practical or hands-on content, "
        "use the provided session titles and descriptions to match that intent. "
        "Mention schedule clashes or capacity only if visible from the provided data. "
        "Do not perform registration or cancellation. The attendee must confirm actions in EventNow."
    )

    user_message = (
        f"{session_context}\n\n"
        f"Attendee preferences or question: {user_preferences}\n\n"
        "Return 2 to 4 session recommendations with short reasons. "
        "End with one sentence telling the attendee to confirm selections in the registration form."
    )

    return [
        {"role": "developer", "content": developer_message},
        {"role": "user", "content": user_message},
    ]


def build_event_context(events):
    lines = ["Published EventNow events:"]

    for event in events:
        lines.append(
            f"- {event.title} | Date: {event.event_date} | "
            f"Time: {event.start_time:%H:%M}-{event.end_time:%H:%M} | "
            f"Location: {event.location or 'Not specified'} | "
            f"Description: {event.description or 'No description provided.'}"
        )

        event_tracks = getattr(event, "prefetched_tracks", event.tracks.all())
        for track in event_tracks:
            session_names = []
            track_sessions = getattr(track, "prefetched_sessions", track.sessions.all())
            for session in track_sessions:
                session_names.append(session.display_title)
            if session_names:
                lines.append(f"  Track {track.name}: {', '.join(session_names)}")

    return "\n".join(lines)


def build_event_recommendation_messages(events, attendee_context, attendee_message):
    event_context = build_event_context(events)
    user_preferences = attendee_message or "The attendee did not provide detailed preferences."

    developer_message = (
        "You are the EventNow AI Session Assistant. "
        "Recommend only from the provided published EventNow events. "
        "Do not invent events, sessions, locations, dates, speakers, or links. "
        "Never recommend events that the attendee context says are already registered. "
        "Use the attendee context to avoid duplicates and make helpful recommendations. "
        "Write like a helpful assistant, not like a static list. "
        "Explain why each event matches the attendee's free-text preferences. "
        "If the provided events do not clearly match the attendee's preferences, say that "
        "there is no suitable match instead of forcing a weak recommendation. "
        "Keep the answer concise and recommend at most 3 events."
    )

    user_message = (
        f"Attendee context:\n{attendee_context}\n\n"
        f"{event_context}\n\n"
        f"Attendee preferences or question: {user_preferences}\n\n"
        "Return the 3 best matching events with short reasons. "
        "If fewer than 3 suitable events are available, return fewer. "
        "Tell the attendee to open an event to review sessions and register."
    )

    return [
        {"role": "developer", "content": developer_message},
        {"role": "user", "content": user_message},
    ]


def build_intent_classification_messages(attendee_message, has_current_event):
    current_page_context = "The attendee is currently viewing an event page."
    if not has_current_event:
        current_page_context = "The attendee is not currently viewing a specific event page."

    developer_message = (
        "You classify EventNow attendee chat messages. "
        "Return only JSON with two string keys: intent and preferences. "
        "Do not add markdown or explanation. "
        "Allowed intent values are: "
        + ", ".join(ALLOWED_ASSISTANT_INTENTS)
        + ". "
        "Use ask_preferences when the attendee wants a recommendation but gives no clear "
        "topic, goal, level, or interest. Examples: 'find me an event', 'recommend sessions', "
        "'I am bored', 'what should I attend'. "
        "Use recommend_events when the attendee gives a topic or goal and wants events. "
        "If the attendee gives a topic such as Linux, music, cooking, AI or cybersecurity, "
        "prefer recommend_events unless they clearly ask for sessions in the current event. "
        "Use recommend_sessions only when the attendee clearly asks for sessions in this "
        "event, this page, here, or the current event. "
        "Use register_guidance for questions about how to register, join, or sign up. "
        "Use cancel_guidance for cancellation or unregister questions. "
        "Use my_events for requests about registered events. "
        "Use my_schedule for requests about the attendee's schedule. "
        "Use out_of_scope for anything outside EventNow events, sessions, registration, "
        "cancellation, or recommendations."
    )

    user_message = (
        f"{current_page_context}\n"
        f"Attendee message: {attendee_message}\n\n"
        "JSON only. Example: {\"intent\": \"ask_preferences\", \"preferences\": \"\"}"
    )

    return [
        {"role": "developer", "content": developer_message},
        {"role": "user", "content": user_message},
    ]


def call_openai_chat_completion(messages):
    api_key = settings.OPENAI_API_KEY
    if not api_key:
        return None

    model = settings.OPENAI_MODEL
    payload = {
        "model": model,
        "messages": messages,
        "max_completion_tokens": 420,
    }

    request = urllib.request.Request(
        OPENAI_CHAT_COMPLETIONS_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=12) as response:
            raw_response = response.read().decode("utf-8")
    except (urllib.error.URLError, TimeoutError, OSError):
        return None

    try:
        data = json.loads(raw_response)
        return data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError, json.JSONDecodeError):
        return None


def parse_intent_response(content):
    if not content:
        return None

    cleaned_content = content.strip()
    if cleaned_content.startswith("```"):
        cleaned_content = cleaned_content.replace("```json", "").replace("```", "").strip()

    try:
        data = json.loads(cleaned_content)
    except json.JSONDecodeError:
        return None

    intent = data.get("intent", "")
    preferences = data.get("preferences", "")

    if intent not in ALLOWED_ASSISTANT_INTENTS:
        return None

    if not isinstance(preferences, str):
        preferences = ""

    return {
        "intent": intent,
        "preferences": preferences.strip(),
    }


def get_ai_session_recommendation(event, sessions, attendee_message):
    if not event or not sessions:
        return None

    messages = build_recommendation_messages(event, sessions, attendee_message)
    return call_openai_chat_completion(messages)


def get_ai_event_recommendation(events, attendee_context, attendee_message):
    if not events:
        return None

    messages = build_event_recommendation_messages(events, attendee_context, attendee_message)
    return call_openai_chat_completion(messages)


def get_ai_message_intent(attendee_message, has_current_event=False):
    if not attendee_message:
        return {"intent": "out_of_scope", "preferences": ""}

    messages = build_intent_classification_messages(attendee_message, has_current_event)
    content = call_openai_chat_completion(messages)
    return parse_intent_response(content)
