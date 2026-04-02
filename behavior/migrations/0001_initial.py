from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("tasks", "0001_initial"),
        ("users", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="BehaviorLog",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("event_type", models.CharField(choices=[("started", "Started"), ("completed", "Completed"), ("delayed", "Delayed"), ("rescheduled", "Rescheduled")], max_length=20)),
                ("completion_minutes", models.PositiveIntegerField(default=0)),
                ("delay_minutes", models.PositiveIntegerField(default=0)),
                ("note", models.CharField(blank=True, max_length=255)),
                ("timestamp", models.DateTimeField(auto_now_add=True)),
                ("task", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="behavior_logs", to="tasks.task")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="behavior_logs", to="users.user")),
            ],
            options={"ordering": ["-timestamp"]},
        ),
    ]

