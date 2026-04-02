from datetime import timedelta

from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.prompt_builder import build_goal_to_tasks_prompt
from ai_engine.response_parser import normalize_task_items
from ai_engine.services import generate_tasks_for_goal
from behavior.models import BehaviorLog
from goals.models import Goal

from .models import Task
from .serializers import TaskSerializer


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = Task.objects.filter(user=self.request.user).select_related("goal")
        status_param = self.request.query_params.get("status")
        if status_param:
            queryset = queryset.filter(status=status_param)
        return queryset

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def perform_update(self, serializer):
        previous = self.get_object()
        task = serializer.save()

        if previous.status != task.status:
            if task.status == Task.STATUS_COMPLETED:
                task.completed_at = timezone.now()
                task.save(update_fields=["completed_at"])
                completion_minutes = int((task.completed_at - task.created_at).total_seconds() / 60)
                BehaviorLog.objects.create(
                    user=task.user,
                    task=task,
                    event_type=BehaviorLog.EVENT_COMPLETED,
                    completion_minutes=max(completion_minutes, 1),
                    delay_minutes=self._calculate_delay_minutes(task),
                    note="Task marked as completed.",
                )
            elif task.status == Task.STATUS_MISSED:
                BehaviorLog.objects.create(
                    user=task.user,
                    task=task,
                    event_type=BehaviorLog.EVENT_DELAYED,
                    delay_minutes=self._calculate_delay_minutes(task),
                    note="Task marked as missed.",
                )

    @staticmethod
    def _calculate_delay_minutes(task: Task) -> int:
        if not task.deadline:
            return 0
        reference = task.completed_at or timezone.now()
        if reference <= task.deadline:
            return 0
        return int((reference - task.deadline).total_seconds() / 60)


class GenerateAITasksAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        goal_id = request.data.get("goal_id")
        custom_goal = request.data.get("goal")
        description = request.data.get("description", "")

        goal = None
        if goal_id:
            goal = Goal.objects.filter(id=goal_id, user=request.user).first()
            if not goal:
                return Response({"detail": "Goal not found."}, status=status.HTTP_404_NOT_FOUND)
            goal_title = goal.title
            goal_description = goal.description
        elif custom_goal:
            goal_title = custom_goal
            goal_description = description
        else:
            return Response({"detail": "Provide goal_id or goal."}, status=status.HTTP_400_BAD_REQUEST)

        prompt = build_goal_to_tasks_prompt(goal_title=goal_title, goal_description=goal_description)
        ai_response = generate_tasks_for_goal(prompt=prompt, goal_title=goal_title, goal_description=goal_description)
        normalized = normalize_task_items(ai_response["tasks"])

        created_tasks = []
        for item in normalized:
            deadline = None
            offset = item.get("deadline_offset_days")
            if offset is not None:
                deadline = timezone.now() + timedelta(days=int(offset))
            created_tasks.append(
                Task.objects.create(
                    user=request.user,
                    goal=goal,
                    title=item["title"],
                    description=item.get("description", ""),
                    priority=item.get("priority", 3),
                    deadline=deadline,
                    estimated_time=item.get("estimated_time", 30),
                    energy_level=item.get("energy_level", Task.ENERGY_MEDIUM),
                    status=item.get("status", Task.STATUS_PENDING),
                    ai_generated=True,
                )
            )

        return Response(
            {
                "provider": ai_response["provider"],
                "goal": goal_title,
                "prompt_preview": prompt[:180],
                "tasks": TaskSerializer(created_tasks, many=True, context={"request": request}).data,
            },
            status=status.HTTP_201_CREATED,
        )
