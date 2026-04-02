from __future__ import annotations

from datetime import datetime, time, timedelta

from django.db.models import Avg
from django.utils import timezone

from behavior.models import BehaviorLog
from tasks.models import Task


ENERGY_SCORES = {"low": 2, "medium": 3, "high": 5}


def calculate_urgency(task: Task, reference_date=None) -> int:
    if not task.deadline:
        return 2
    reference_date = reference_date or timezone.now()
    delta_days = (task.deadline.date() - reference_date.date()).days
    if delta_days <= 0:
        return 5
    if delta_days == 1:
        return 4
    if delta_days <= 3:
        return 3
    if delta_days <= 7:
        return 2
    return 1


def calculate_energy_match(task: Task, current_energy: str) -> int:
    return 5 if task.energy_level == current_energy else 3 if current_energy == "medium" else 2


def calculate_user_preference_score(task: Task) -> int:
    averages = (
        BehaviorLog.objects.filter(task__user=task.user, event_type=BehaviorLog.EVENT_COMPLETED)
        .values("task__energy_level")
        .annotate(avg_completion=Avg("completion_minutes"))
    )
    by_energy = {row["task__energy_level"]: row["avg_completion"] for row in averages}
    if task.energy_level not in by_energy:
        preferred = task.user.preferred_energy
        return 5 if task.energy_level == preferred else 3

    baseline = by_energy[task.energy_level] or task.estimated_time
    if baseline <= task.estimated_time:
        return 5
    if baseline <= task.estimated_time * 1.25:
        return 4
    return 2


def score_task(task: Task, current_energy: str) -> float:
    priority = task.priority
    urgency = calculate_urgency(task)
    energy_match = calculate_energy_match(task, current_energy)
    user_pref = calculate_user_preference_score(task)
    return round(priority * 0.4 + urgency * 0.3 + energy_match * 0.2 + user_pref * 0.1, 2)


def build_daily_plan(user, schedule_date, current_energy="medium", available_minutes=480):
    tasks = list(
        Task.objects.filter(user=user, status__in=[Task.STATUS_PENDING, Task.STATUS_IN_PROGRESS]).select_related("goal")
    )
    ranked = sorted(tasks, key=lambda task: score_task(task, current_energy), reverse=True)

    start_time = datetime.combine(schedule_date, user.preferred_focus_start, tzinfo=timezone.get_current_timezone())
    plan = []
    consumed = 0

    for task in ranked:
        if consumed + task.estimated_time > available_minutes:
            continue
        start = start_time + timedelta(minutes=consumed)
        end = start + timedelta(minutes=task.estimated_time)
        task.scheduled_for = start
        task.save(update_fields=["scheduled_for"])
        plan.append(
            {
                "task_id": task.id,
                "title": task.title,
                "priority": task.priority,
                "energy_level": task.energy_level,
                "estimated_time": task.estimated_time,
                "deadline": task.deadline.isoformat() if task.deadline else None,
                "score": score_task(task, current_energy),
                "slot_start": start.isoformat(),
                "slot_end": end.isoformat(),
                "goal": task.goal.title if task.goal else None,
            }
        )
        consumed += task.estimated_time

    return {
        "date": schedule_date.isoformat(),
        "available_minutes": available_minutes,
        "used_minutes": consumed,
        "free_minutes": max(available_minutes - consumed, 0),
        "current_energy": current_energy,
        "tasks": plan,
    }


def choose_next_task(user, current_energy="medium"):
    tasks = Task.objects.filter(user=user, status__in=[Task.STATUS_PENDING, Task.STATUS_IN_PROGRESS])
    if not tasks.exists():
        return None
    return max(tasks, key=lambda task: score_task(task, current_energy))


def replan_overdue_tasks(user):
    now = timezone.now()
    overdue = Task.objects.filter(user=user, status=Task.STATUS_PENDING, deadline__lt=now).order_by("deadline")
    updated = []
    for index, task in enumerate(overdue, start=1):
        task.deadline = now + timedelta(days=index)
        task.status = Task.STATUS_PENDING
        task.save(update_fields=["deadline", "status", "updated_at"])
        BehaviorLog.objects.create(
            user=user,
            task=task,
            event_type=BehaviorLog.EVENT_RESCHEDULED,
            delay_minutes=int((now - task.created_at).total_seconds() / 60),
            note="Task automatically replanned after missing its deadline.",
        )
        updated.append(task)
    return updated

