from django.conf import settings
from django.db import models


class InsightsCache(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="insight_caches")
    cache_date = models.DateField()
    payload = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-cache_date", "-created_at"]
        unique_together = ("user", "cache_date")

    def __str__(self) -> str:
        return f"{self.user} - {self.cache_date}"

