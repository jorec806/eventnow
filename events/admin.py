from django.contrib import admin

from .models import Event, Session, Track


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "organizer",
        "event_date",
        "start_time",
        "end_time",
        "is_published",
        "created_at",
    )
    list_filter = ("is_published", "event_date", "created_at")
    search_fields = ("title", "slug", "description", "location", "organizer__email")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at",)
    list_per_page = 25


@admin.register(Track)
class TrackAdmin(admin.ModelAdmin):
    list_display = ("name", "event", "order")
    list_filter = ("event",)
    search_fields = ("name", "description", "event__title")
    list_per_page = 25


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ("title", "track", "start_time", "end_time", "capacity", "created_at")
    list_filter = ("track__event", "track", "start_time", "created_at")
    search_fields = ("title", "description", "speaker_name", "track__name", "track__event__title")
    readonly_fields = ("created_at",)
    list_per_page = 25
