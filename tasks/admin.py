from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "priority", "status", "deadline", "energy_level", "ai_generated")
    list_filter = ("status", "energy_level", "ai_generated")
    search_fields = ("title", "description", "user__username")

