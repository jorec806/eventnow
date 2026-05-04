from datetime import time

from django.db import migrations, models


def copy_session_times(apps, schema_editor):
    Session = apps.get_model("events", "Session")
    for session in Session.objects.all():
        if session.start_time:
            session.temp_start_time = session.start_time.time().replace(
                second=0,
                microsecond=0,
            )
        if session.end_time:
            session.temp_end_time = session.end_time.time().replace(
                second=0,
                microsecond=0,
            )
        session.save(update_fields=["temp_start_time", "temp_end_time"])


class Migration(migrations.Migration):

    dependencies = [
        ("events", "0001_initial"),
    ]

    operations = [
        migrations.RenameField(
            model_name="event",
            old_name="start_date",
            new_name="event_date",
        ),
        migrations.AddField(
            model_name="event",
            name="start_time",
            field=models.TimeField(default=time(8, 0)),
        ),
        migrations.AddField(
            model_name="event",
            name="end_time",
            field=models.TimeField(default=time(17, 0)),
        ),
        migrations.RemoveField(
            model_name="event",
            name="end_date",
        ),
        migrations.AddField(
            model_name="session",
            name="temp_start_time",
            field=models.TimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="session",
            name="temp_end_time",
            field=models.TimeField(blank=True, null=True),
        ),
        migrations.RunPython(copy_session_times, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name="session",
            name="start_time",
        ),
        migrations.RemoveField(
            model_name="session",
            name="end_time",
        ),
        migrations.RenameField(
            model_name="session",
            old_name="temp_start_time",
            new_name="start_time",
        ),
        migrations.RenameField(
            model_name="session",
            old_name="temp_end_time",
            new_name="end_time",
        ),
    ]
