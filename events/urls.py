from django.urls import path

from . import views

app_name = "events"

urlpatterns = [
    path("events/", views.dashboard_view, name="dashboard"),
    ##new
    path("help/", views.help_view, name="help"),
    ##
    path("events/create/", views.event_create_view, name="event_create"),
    path("events/<int:pk>/edit/", views.event_edit_view, name="event_edit"),
    path("events/<int:pk>/publish/", views.event_publish_view, name="event_publish"),
    path("events/<int:pk>/delete/", view=views.event_delete_view, name="event_delete"),
    path("events/<int:pk>/manage/", views.event_manage_view, name="event_manage"),
    path("events/<int:pk>/schedule/", views.event_schedule_view, name="event_schedule"),
    path(
        "events/<int:pk>/registrations/",
        views.event_registrations_view,
        name="event_registrations",
    ),
    path(
        "events/<int:pk>/tracks/create/", views.track_create_view, name="track_create"
    ),
    path(
        "events/<int:event_pk>/tracks/<int:track_pk>/edit/",
        views.track_edit_view,
        name="track_edit",
    ),
    path(
        "events/<int:event_pk>/tracks/<int:track_pk>/delete/",
        views.track_delete_view,
        name="track_delete",
    ),
    path(
        "events/<int:event_pk>/tracks/<int:track_pk>/sessions/create/",
        views.session_create_view,
        name="session_create",
    ),
    path(
        "events/<int:event_pk>/sessions/<int:session_pk>/edit/",
        views.session_edit_view,
        name="session_edit",
    ),
    path(
        "events/<int:event_pk>/sessions/<int:session_pk>/delete/",
        views.session_delete_view,
        name="session_delete",
    ),
    path("browse/", views.browse_view, name="browse"),
    path("my-events/", views.attendee_events_view, name="attendee_events"),
    path(
        "ai-assistant/message/",
        views.ai_assistant_message_view,
        name="ai_assistant_message",
    ),
    path(
        "events/<slug:slug>/my-schedule/",
        views.attendee_schedule_view,
        name="attendee_schedule",
    ),
    path(
        "events/<slug:slug>/cancel-registration/",
        views.cancel_registration_view,
        name="cancel_registration",
    ),
    path(
        "events/<slug:slug>/register/", views.event_register_view, name="event_register"
    ),
    path("events/<slug:slug>/", views.public_event_view, name="public_event"),
]
