from django.contrib import admin

from .models import InsightsCache


@admin.register(InsightsCache)
class InsightsCacheAdmin(admin.ModelAdmin):
    list_display = ("user", "cache_date", "created_at")

