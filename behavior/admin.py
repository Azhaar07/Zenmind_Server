from django.contrib import admin

from .models import BehaviorLog


@admin.register(BehaviorLog)
class BehaviorLogAdmin(admin.ModelAdmin):
    list_display = ("user", "task", "event_type", "completion_minutes", "delay_minutes", "timestamp")
    list_filter = ("event_type",)

