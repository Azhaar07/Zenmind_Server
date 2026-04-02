from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ENERGY_LOW = "low"
    ENERGY_MEDIUM = "medium"
    ENERGY_HIGH = "high"
    ENERGY_CHOICES = [
        (ENERGY_LOW, "Low"),
        (ENERGY_MEDIUM, "Medium"),
        (ENERGY_HIGH, "High"),
    ]

    email = models.EmailField(unique=True)
    preferred_energy = models.CharField(max_length=10, choices=ENERGY_CHOICES, default=ENERGY_MEDIUM)
    preferred_focus_start = models.TimeField(default="09:00")
    average_session_minutes = models.PositiveIntegerField(default=90)
    timezone = models.CharField(max_length=64, default="UTC")

    REQUIRED_FIELDS = ["email"]

    def __str__(self) -> str:
        return self.username

