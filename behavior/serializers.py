from rest_framework import serializers

from tasks.models import Task

from .models import BehaviorLog


class BehaviorLogSerializer(serializers.ModelSerializer):
    task_id = serializers.PrimaryKeyRelatedField(queryset=Task.objects.all(), source="task")

    class Meta:
        model = BehaviorLog
        fields = [
            "id",
            "user",
            "task",
            "task_id",
            "event_type",
            "completion_minutes",
            "delay_minutes",
            "note",
            "timestamp",
        ]
        read_only_fields = ("user", "task", "timestamp")

    def validate_task(self, task):
        request = self.context["request"]
        if task.user != request.user:
            raise serializers.ValidationError("You can only log behavior for your own tasks.")
        return task

