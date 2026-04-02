from django.conf import settings
from django.db import models


class Schedule(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="schedules")
    date = models.DateField()
    plan = models.JSONField(default=list)
    summary = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]
        unique_together = ("user", "date")

    def __str__(self) -> str:
        return f"{self.user} - {self.date}"

