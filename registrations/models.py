from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from events.models import Event, Session


class Registration(models.Model):
    STATUS_CONFIRMED = "confirmed"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_CONFIRMED, "Confirmed"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="registrations",
    )
    attendee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="registrations",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_CONFIRMED,
    )
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-registered_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["event", "attendee"],
                name="unique_registration_per_attendee_event",
            )
        ]

    def __str__(self):
        return f"{self.attendee} -> {self.event}"

    def clean(self):
        if self.attendee_id and self.attendee.role != "attendee":
            raise ValidationError("Only attendee users can register for events.")


class RegistrationSession(models.Model):
    registration = models.ForeignKey(
        Registration,
        on_delete=models.CASCADE,
        related_name="selected_sessions",
    )
    session = models.ForeignKey(
        Session,
        on_delete=models.CASCADE,
        related_name="registration_sessions",
    )

    class Meta:
        ordering = ["session__start_time", "session__id"]
        constraints = [
            models.UniqueConstraint(
                fields=["registration", "session"],
                name="unique_session_per_registration",
            )
        ]

    def __str__(self):
        return f"{self.registration} -> {self.session}"

    def clean(self):
        if not self.registration_id or not self.session_id:
            return

        if self.session.event != self.registration.event:
            raise ValidationError(
                "Selected session must belong to the same event as the registration."
            )

        selected_count = RegistrationSession.objects.filter(
            session=self.session,
            registration__status=Registration.STATUS_CONFIRMED,
        ).exclude(pk=self.pk).count()

        if selected_count >= self.session.capacity:
            raise ValidationError("Selected session is already at full capacity.")
