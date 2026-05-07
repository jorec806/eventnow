from django import forms

from events.models import Session, time_to_minutes


class RegistrationForm(forms.Form):
    sessions = forms.ModelMultipleChoiceField(
        queryset=Session.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    def __init__(self, *args, event=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.event = event
        if event:
            self.fields["sessions"].queryset = Session.objects.filter(
                track__event=event,
                start_time__isnull=False,
                end_time__isnull=False,
            ).select_related("track")

    def clean_sessions(self):
        sessions = self.cleaned_data["sessions"]

        for session in sessions:
            if session.event != self.event:
                raise forms.ValidationError(
                    "Selected sessions must belong to this event."
                )
            if session.is_full:
                raise forms.ValidationError(
                    f"{session.title} is already at full capacity."
                )

        selected_sessions = list(sessions)
        first_index = 0
        while first_index < len(selected_sessions):
            session = selected_sessions[first_index]
            session_start = time_to_minutes(session.start_time)
            session_end = time_to_minutes(session.end_time)

            second_index = first_index + 1
            while second_index < len(selected_sessions):
                other_session = selected_sessions[second_index]
                other_start = time_to_minutes(other_session.start_time)
                other_end = time_to_minutes(other_session.end_time)

                if session_start < other_end and session_end > other_start:
                    raise forms.ValidationError(
                        f"{session.title} clashes with {other_session.title}."
                    )

                second_index += 1

            first_index += 1

        return sessions
