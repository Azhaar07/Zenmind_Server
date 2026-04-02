from datetime import timedelta

from django.db.models import Avg
from django.utils import timezone
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from behavior.models import BehaviorLog
from tasks.models import Task

from .models import InsightsCache


class ProductivityStatsAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        total_tasks = Task.objects.filter(user=user).count()
        completed_tasks = Task.objects.filter(user=user, status=Task.STATUS_COMPLETED).count()
        delayed_tasks = BehaviorLog.objects.filter(user=user, event_type=BehaviorLog.EVENT_DELAYED).count()
        avg_completion = (
            BehaviorLog.objects.filter(user=user, event_type=BehaviorLog.EVENT_COMPLETED).aggregate(
                avg=Avg("completion_minutes")
            )["avg"]
            or 0
        )
        weekly_completed = Task.objects.filter(
            user=user,
            status=Task.STATUS_COMPLETED,
            completed_at__gte=timezone.now() - timedelta(days=7),
        ).count()
        on_time_completed = BehaviorLog.objects.filter(
            user=user, event_type=BehaviorLog.EVENT_COMPLETED, delay_minutes=0
        ).count()
        completion_rate = round((completed_tasks / total_tasks) * 100, 2) if total_tasks else 0
        on_time_rate = round((on_time_completed / completed_tasks) * 100, 2) if completed_tasks else 0
        productivity_score = round((completion_rate * 0.6) + (on_time_rate * 0.4), 2)

        payload = {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "completion_rate": completion_rate,
            "delayed_tasks": delayed_tasks,
            "average_completion_minutes": round(avg_completion, 2),
            "weekly_completed_tasks": weekly_completed,
            "on_time_rate": on_time_rate,
            "productivity_score": productivity_score,
        }
        InsightsCache.objects.update_or_create(
            user=user,
            cache_date=timezone.localdate(),
            defaults={"payload": payload},
        )
        return Response(payload)
