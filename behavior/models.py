from django.conf import settings
from django.db import models


class BehaviorLog(models.Model):
    EVENT_STARTED = "started"
    EVENT_COMPLETED = "completed"
    EVENT_DELAYED = "delayed"
    EVENT_RESCHEDULED = "rescheduled"
    EVENT_CHOICES = [
        (EVENT_STARTED, "Started"),
        (EVENT_COMPLETED, "Completed"),
        (EVENT_DELAYED, "Delayed"),
        (EVENT_RESCHEDULED, "Rescheduled"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="behavior_logs")
    task = models.ForeignKey("tasks.Task", on_delete=models.CASCADE, related_name="behavior_logs")
    event_type = models.CharField(max_length=20, choices=EVENT_CHOICES)
    completion_minutes = models.PositiveIntegerField(default=0)
    delay_minutes = models.PositiveIntegerField(default=0)
    note = models.CharField(max_length=255, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self) -> str:
        return f"{self.user} - {self.event_type} - {self.task}"

