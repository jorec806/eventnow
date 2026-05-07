from django.db import migrations


def create_organizer_subscriptions(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    Subscription = apps.get_model("accounts", "Subscription")

    organizers = User.objects.filter(role="organizer")
    for organizer in organizers:
        Subscription.objects.get_or_create(user=organizer)


def remove_auto_created_subscriptions(apps, schema_editor):
    # Keep existing subscription records if this migration is rolled back.
    # Deleting them could remove data that an admin has already edited.
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0003_alter_user_email"),
    ]

    operations = [
        migrations.RunPython(
            create_organizer_subscriptions,
            remove_auto_created_subscriptions,
        ),
    ]
