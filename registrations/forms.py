from django import forms

from events.models import Session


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

        return sessions
