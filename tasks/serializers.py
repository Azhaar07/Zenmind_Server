from rest_framework import serializers

from goals.models import Goal

from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    goal_id = serializers.PrimaryKeyRelatedField(
        queryset=Goal.objects.all(),
        source="goal",
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Task
        fields = [
            "id",
            "user",
            "goal",
            "goal_id",
            "title",
            "description",
            "priority",
            "deadline",
            "estimated_time",
            "energy_level",
            "status",
            "ai_generated",
            "scheduled_for",
            "completed_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ("user", "goal", "ai_generated", "completed_at", "created_at", "updated_at")

    def validate_priority(self, value: int) -> int:
        if value < 1 or value > 5:
            raise serializers.ValidationError("Priority must be between 1 and 5.")
        return value

    def validate_goal(self, goal):
        request = self.context["request"]
        if goal and goal.user != request.user:
            raise serializers.ValidationError("You can only attach your own goals.")
        return goal

