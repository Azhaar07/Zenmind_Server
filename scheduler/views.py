from datetime import date

from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from behavior.models import BehaviorLog
from tasks.models import Task

from .models import Schedule
from .serializers import ScheduleSerializer
from .services import build_daily_plan, choose_next_task, replan_overdue_tasks


class OptimizeScheduleAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        current_energy = request.data.get("current_energy", request.user.preferred_energy)
        available_minutes = int(request.data.get("available_minutes", 480))
        target_date = request.data.get("date")
        schedule_date = date.fromisoformat(target_date) if target_date else timezone.localdate()

        plan_data = build_daily_plan(
            user=request.user,
            schedule_date=schedule_date,
            current_energy=current_energy,
            available_minutes=available_minutes,
        )
        schedule, _ = Schedule.objects.update_or_create(
            user=request.user,
            date=schedule_date,
            defaults={"plan": plan_data["tasks"], "summary": plan_data},
        )
        return Response(ScheduleSerializer(schedule).data)


class NextTaskAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        current_energy = request.query_params.get("current_energy", request.user.preferred_energy)
        task = choose_next_task(request.user, current_energy=current_energy)
        if not task:
            return Response({"message": "You are all caught up for now."})
        return Response(
            {
                "task_id": task.id,
                "title": task.title,
                "description": task.description,
                "priority": task.priority,
                "energy_level": task.energy_level,
                "estimated_time": task.estimated_time,
                "deadline": task.deadline.isoformat() if task.deadline else None,
            }
        )


class ReplanScheduleAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        tasks = replan_overdue_tasks(request.user)
        serialized = [
            {
                "task_id": task.id,
                "title": task.title,
                "new_deadline": task.deadline.isoformat() if task.deadline else None,
            }
            for task in tasks
        ]
        return Response({"replanned_count": len(tasks), "tasks": serialized}, status=status.HTTP_200_OK)

