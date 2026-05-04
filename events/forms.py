from django import forms

from .models import (
    ALLOWED_TIME_SLOTS,
    MIN_SESSION_MINUTES,
    Event,
    Session,
    Track,
    is_allowed_time_slot,
    minutes_to_time,
    time_to_minutes,
)


def time_slot_choices():
    return [(slot.strftime("%H:%M"), slot.strftime("%H:%M")) for slot in ALLOWED_TIME_SLOTS]


def format_time_slot(value):
    if not value:
        return None
    return value.strftime("%H:%M")


class EventForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.is_bound:
            return

        self.initial["start_time"] = format_time_slot(self.instance.start_time)
        self.initial["end_time"] = format_time_slot(self.instance.end_time)

    class Meta:
        model = Event
        fields = [
            "title",
            "description",
            "event_date",
            "start_time",
            "end_time",
            "location",
        ]
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Global Tech Summit 2026",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "placeholder": "Describe the event for attendees.",
                    "rows": 5,
                }
            ),
            "event_date": forms.DateInput(
                format="%Y-%m-%d",
                attrs={
                    "class": "form-control",
                    "type": "date",
                }
            ),
            "start_time": forms.Select(
                choices=time_slot_choices(),
                attrs={"class": "form-select"},
            ),
            "end_time": forms.Select(
                choices=time_slot_choices(),
                attrs={"class": "form-select"},
            ),
            "location": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Brisbane Convention Centre",
                }
            ),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get("start_time")
        end_time = cleaned_data.get("end_time")

        if start_time and not is_allowed_time_slot(start_time):
            self.add_error("start_time", "Choose a time in 30-minute slots.")
        if end_time and not is_allowed_time_slot(end_time):
            self.add_error("end_time", "Choose a time in 30-minute slots.")

        if (
            start_time
            and end_time
            and time_to_minutes(end_time) <= time_to_minutes(start_time)
        ):
            self.add_error("end_time", "End time must be after start time.")

        return cleaned_data


class TrackForm(forms.ModelForm):
    def __init__(self, *args, event=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.event = event

    class Meta:
        model = Track
        fields = ["name", "description", "order"]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Main Stage",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "placeholder": "Describe this track.",
                    "rows": 3,
                }
            ),
            "order": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 0,
                }
            ),
        }

    def clean(self):
        cleaned_data = super().clean()
        if self.event and not self.instance.pk:
            track_count = Track.objects.filter(event=self.event).count()
            if track_count >= 4:
                raise forms.ValidationError("An event cannot have more than 4 tracks.")
        return cleaned_data


class SessionForm(forms.ModelForm):
    def __init__(self, *args, track=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.track = track
        if self.is_bound:
            return

        if self.instance.pk:
            self.initial["start_time"] = format_time_slot(self.instance.start_time)
            self.initial["end_time"] = format_time_slot(self.instance.end_time)
        elif track:
            start_time = track.event.start_time
            end_minutes = min(
                time_to_minutes(start_time) + MIN_SESSION_MINUTES,
                time_to_minutes(track.event.end_time),
            )
            self.initial["start_time"] = format_time_slot(start_time)
            self.initial["end_time"] = format_time_slot(minutes_to_time(end_minutes))

    class Meta:
        model = Session
        fields = [
            "title",
            "description",
            "speaker_name",
            "start_time",
            "end_time",
            "capacity",
        ]
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Building Django Forms",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "placeholder": "Describe this session.",
                    "rows": 3,
                }
            ),
            "speaker_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Alex Rivera",
                }
            ),
            "start_time": forms.Select(
                choices=time_slot_choices(),
                attrs={"class": "form-select"},
            ),
            "end_time": forms.Select(
                choices=time_slot_choices(),
                attrs={"class": "form-select"},
            ),
            "capacity": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 1,
                }
            ),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get("start_time")
        end_time = cleaned_data.get("end_time")
        capacity = cleaned_data.get("capacity")

        if capacity is not None and capacity < 1:
            self.add_error("capacity", "Capacity must be at least 1.")

        if start_time and not is_allowed_time_slot(start_time):
            self.add_error("start_time", "Choose a time in 30-minute slots.")

        if end_time and not is_allowed_time_slot(end_time):
            self.add_error("end_time", "Choose a time in 30-minute slots.")

        if bool(start_time) != bool(end_time):
            raise forms.ValidationError("Start time and end time must be set together.")

        if (
            start_time
            and end_time
            and time_to_minutes(end_time) <= time_to_minutes(start_time)
        ):
            self.add_error("end_time", "End time must be after start time.")

        if start_time and end_time:
            duration = time_to_minutes(end_time) - time_to_minutes(start_time)
            if duration < MIN_SESSION_MINUTES:
                self.add_error("end_time", "Session duration must be at least 1 hour.")

        if self.track and start_time and end_time:
            event_start = time_to_minutes(self.track.event.start_time)
            event_end = time_to_minutes(self.track.event.end_time)
            session_start = time_to_minutes(start_time)
            session_end = time_to_minutes(end_time)

            if session_start < event_start or session_end > event_end:
                raise forms.ValidationError(
                    "Session time must be inside the event start and end time."
                )

        if self.track and start_time and end_time:
            new_start = time_to_minutes(start_time)
            new_end = time_to_minutes(end_time)
            existing_sessions = Session.objects.filter(track=self.track).exclude(
                pk=self.instance.pk
            )
            for session in existing_sessions:
                if not session.start_time or not session.end_time:
                    continue
                existing_start = time_to_minutes(session.start_time)
                existing_end = time_to_minutes(session.end_time)
                if existing_start < new_end and existing_end > new_start:
                    raise forms.ValidationError(
                        "This session overlaps with another session in the same track."
                    )

        return cleaned_data
