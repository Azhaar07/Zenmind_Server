from django.contrib import admin

from .models import Goal


@admin.register(Goal)
class GoalAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "status", "target_date", "created_at")
    list_filter = ("status",)
    search_fields = ("title", "description", "user__username")

