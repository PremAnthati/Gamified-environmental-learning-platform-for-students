from django.core.management import BaseCommand, CommandError, call_command
from django.db import connections
from django.db.migrations.recorder import MigrationRecorder


class Command(BaseCommand):
    help = "Export accounts and legacy application records from a read-only SQLite snapshot."

    def handle(self, **options):
        if "legacy" not in connections:
            raise CommandError(
                "Set PRAKRUTHI_LEGACY_SQLITE to a read-only migration snapshot."
            )
        connection = connections["legacy"]
        applied = MigrationRecorder(connection).applied_migrations()
        required = {
            ("auth", "0012_alter_user_first_name_max_length"),
            (
                "api",
                "0002_alter_usertask_user_alter_progress_user_userprofile_and_more",
            ),
        }
        if not required.issubset(applied):
            raise CommandError(
                "The SQLite snapshot must use the current legacy user schema."
            )
        with connection.cursor() as cursor:
            cursor.execute("PRAGMA foreign_key_check")
            if cursor.fetchone() is not None:
                raise CommandError("The SQLite snapshot contains invalid foreign keys.")
        call_command(
            "dumpdata",
            "auth",
            "admin",
            "api",
            database="legacy",
            use_base_manager=True,
            use_natural_foreign_keys=True,
            exclude=["auth.permission"],
            format="json",
            stdout=self.stdout,
            verbosity=0,
        )
