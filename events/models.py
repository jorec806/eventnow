from datetime import time

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.text import slugify


TIME_SLOT_START_HOUR = 6
MIN_SESSION_MINUTES = 60
SESSION_COLOR_COUNT = 20


def build_time_slots():
    slots = []
    for hour in range(TIME_SLOT_START_HOUR, 24):
        slots.append(time(hour, 0))
        slots.append(time(hour, 30))
    slots.append(time(0, 0))
    return slots


ALLOWED_TIME_SLOTS = build_time_slots()


def time_to_minutes(value):
    if value == time(0, 0):
        return 24 * 60
    return value.hour * 60 + value.minute


def minutes_to_time(value):
    if value == 24 * 60:
        return time(0, 0)
    hour = value // 60
    minute = value % 60
    return time(hour, minute)


def is_allowed_time_slot(value):
    return value in ALLOWED_TIME_SLOTS


def validate_time_slot(value, field_name):
    if value and not is_allowed_time_slot(value):
        raise ValidationError(
            {field_name: "Choose a time in 30-minute slots between 06:00 and 00:00."}
        )


class Event(models.Model):
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="events",
    )
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField(blank=True)
    event_date = models.DateField()
    start_time = models.TimeField(default=time(8, 0))
    end_time = models.TimeField(default=time(17, 0))
    location = models.CharField(max_length=255, blank=True)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def clean(self):
        validate_time_slot(self.start_time, "start_time")
        validate_time_slot(self.end_time, "end_time")

        if self.start_time and self.end_time:
            start_minutes = time_to_minutes(self.start_time)
            end_minutes = time_to_minutes(self.end_time)
            if end_minutes <= start_minutes:
                raise ValidationError({"end_time": "End time must be after start time."})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()
        super().save(*args, **kwargs)

    def _generate_unique_slug(self):
        base_slug = slugify(self.title) or "event"
        slug = base_slug
        counter = 2

        while Event.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1

        return slug


class Track(models.Model):
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="tracks",
    )
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.event.title} - {self.name}"

    def clean(self):
        if not self.event_id:
            return

        existing_tracks = Track.objects.filter(event=self.event).exclude(pk=self.pk)
        if existing_tracks.count() >= 4:
            raise ValidationError("An event cannot have more than 4 tracks.")


class Session(models.Model):
    track = models.ForeignKey(
        Track,
        on_delete=models.CASCADE,
        related_name="sessions",
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    speaker_name = models.CharField(max_length=150, blank=True)
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    capacity = models.PositiveIntegerField(default=50)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["start_time", "id"]

    def __str__(self):
        return self.title

    @property
    def event(self):
        return self.track.event

    @property
    def confirmed_registration_count(self):
        return self.registration_sessions.filter(
            registration__status="confirmed",
        ).count()

    @property
    def remaining_capacity(self):
        remaining = self.capacity - self.confirmed_registration_count
        return max(remaining, 0)

    @property
    def is_full(self):
        return self.remaining_capacity == 0

    @property
    def display_title(self):
        if not self.track_id:
            return self.title

        track_prefix = f"{self.track.name}: "
        if self.title.startswith(track_prefix):
            return self.title[len(track_prefix) :]

        return self.title

    @property
    def color_class(self):
        if not self.pk:
            return "light-purple"
        color_names = [
            "purple",
            "blue",
            "green",
            "yellow",
            "pink",
            "mint",
            "orange",
            "cyan",
            "rose",
            "teal",
            "lavender",
            "sky",
            "lime",
            "peach",
            "indigo",
            "amber",
            "coral",
            "aqua",
            "violet",
            "slate",
        ]
        return f"light-{color_names[(self.pk - 1) % SESSION_COLOR_COUNT]}"

    def clean(self):
        validate_time_slot(self.start_time, "start_time")
        validate_time_slot(self.end_time, "end_time")

        if bool(self.start_time) != bool(self.end_time):
            raise ValidationError("Start time and end time must be set together.")

        if not self.track_id or not self.start_time or not self.end_time:
            return

        start_minutes = time_to_minutes(self.start_time)
        end_minutes = time_to_minutes(self.end_time)
        event_start_minutes = time_to_minutes(self.event.start_time)
        event_end_minutes = time_to_minutes(self.event.end_time)

        if end_minutes <= start_minutes:
            raise ValidationError(
                {"end_time": "Session end time must be later than the start time."}
            )

        if end_minutes - start_minutes < MIN_SESSION_MINUTES:
            raise ValidationError(
                {"end_time": "Session duration must be at least 1 hour."}
            )

        if start_minutes < event_start_minutes or end_minutes > event_end_minutes:
            raise ValidationError(
                "Session time must be inside the event start and end time."
            )

        existing_sessions = Session.objects.filter(track=self.track).exclude(pk=self.pk)
        for session in existing_sessions:
            if not session.start_time or not session.end_time:
                continue
            existing_start = time_to_minutes(session.start_time)
            existing_end = time_to_minutes(session.end_time)
            if existing_start < end_minutes and existing_end > start_minutes:
                raise ValidationError(
                    "This session overlaps with another session in the same track."
                )
