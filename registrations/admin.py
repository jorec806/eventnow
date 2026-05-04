from django.contrib import admin

from .models import Registration, RegistrationSession


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ("attendee", "event", "status", "registered_at")
    list_filter = ("status", "event", "registered_at")
    search_fields = (
        "attendee__username",
        "attendee__email",
        "attendee__first_name",
        "attendee__last_name",
        "event__title",
    )
    readonly_fields = ("registered_at",)
    list_per_page = 25


@admin.register(RegistrationSession)
class RegistrationSessionAdmin(admin.ModelAdmin):
    list_display = ("registration", "session")
    list_filter = ("registration__event", "session__track")
    search_fields = (
        "registration__attendee__username",
        "registration__attendee__email",
        "registration__event__title",
        "session__title",
    )
    list_per_page = 25
