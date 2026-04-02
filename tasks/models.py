from django.conf import settings
from django.db import models


class Task(models.Model):
    ENERGY_LOW = "low"
    ENERGY_MEDIUM = "medium"
    ENERGY_HIGH = "high"
    ENERGY_CHOICES = [
        (ENERGY_LOW, "Low"),
        (ENERGY_MEDIUM, "Medium"),
        (ENERGY_HIGH, "High"),
    ]

    STATUS_PENDING = "pending"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_COMPLETED = "completed"
    STATUS_MISSED = "missed"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_IN_PROGRESS, "In Progress"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_MISSED, "Missed"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tasks")
    goal = models.ForeignKey("goals.Goal", on_delete=models.SET_NULL, null=True, blank=True, related_name="tasks")
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    priority = models.PositiveSmallIntegerField(default=3)
    deadline = models.DateTimeField(null=True, blank=True)
    estimated_time = models.PositiveIntegerField(help_text="Estimated time in minutes", default=30)
    energy_level = models.CharField(max_length=10, choices=ENERGY_CHOICES, default=ENERGY_MEDIUM)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    ai_generated = models.BooleanField(default=False)
    scheduled_for = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["status", "-priority", "deadline", "-created_at"]

    def __str__(self) -> str:
        return self.title

