from __future__ import annotations

from django.conf import settings

from .llm_client import generate_goal_breakdown

try:
    from celery import shared_task
except ImportError:  # pragma: no cover
    shared_task = None


def generate_tasks_for_goal(prompt: str, goal_title: str, goal_description: str = "") -> dict:
    if settings.USE_CELERY and shared_task:
        return generate_tasks_for_goal_task.delay(prompt, goal_title, goal_description).get()
    return generate_goal_breakdown(prompt, goal_title, goal_description)


if shared_task:
    @shared_task
    def generate_tasks_for_goal_task(prompt: str, goal_title: str, goal_description: str = "") -> dict:
        return generate_goal_breakdown(prompt, goal_title, goal_description)

