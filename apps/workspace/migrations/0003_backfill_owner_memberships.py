from django.conf import settings
from django.db import migrations


def backfill_owner_memberships(apps, schema_editor):
    Workspace = apps.get_model("workspace", "Workspace")
    Membership = apps.get_model("workspace", "WorkspaceMembership")
    for workspace in Workspace.objects.all():
        Membership.objects.get_or_create(
            workspace=workspace,
            user_id=workspace.owner_id,
            defaults={"role": "owner"},
        )


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("workspace", "0002_workspacemembership_workspace_members_and_more"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(backfill_owner_memberships, noop),
    ]
