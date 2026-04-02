from __future__ import annotations

import json
from importlib import import_module

from django.conf import settings


def dummy_goal_breakdown(goal_title: str, goal_description: str = "") -> dict:
    return {
        "provider": "dummy-ai",
        "tasks": [
            {
                "title": f"Clarify the outcome for {goal_title}",
                "description": "Define what success looks like and turn it into a short checklist.",
                "priority": 5,
                "deadline_offset_days": 1,
                "estimated_time": 30,
                "energy_level": "medium",
                "status": "pending",
            },
            {
                "title": "Break the work into focused milestones",
                "description": "Split the goal into smaller weekly or daily milestones you can finish.",
                "priority": 4,
                "deadline_offset_days": 2,
                "estimated_time": 45,
                "energy_level": "high",
                "status": "pending",
            },
            {
                "title": "Prepare the resources you need",
                "description": f"Gather tools, notes, and references for: {goal_description or goal_title}.",
                "priority": 3,
                "deadline_offset_days": 2,
                "estimated_time": 25,
                "energy_level": "low",
                "status": "pending",
            },
            {
                "title": "Complete the first deep work session",
                "description": "Schedule and finish the highest-impact work block for this goal.",
                "priority": 5,
                "deadline_offset_days": 3,
                "estimated_time": 60,
                "energy_level": "high",
                "status": "pending",
            },
            {
                "title": "Review progress and adjust the plan",
                "description": "Check what worked, what slipped, and update the next set of actions.",
                "priority": 4,
                "deadline_offset_days": 5,
                "estimated_time": 20,
                "energy_level": "medium",
                "status": "pending",
            },
        ],
    }


def generate_goal_breakdown(prompt: str, goal_title: str, goal_description: str = "") -> dict:
    if not settings.OPENAI_API_KEY:
        return dummy_goal_breakdown(goal_title, goal_description)

    try:
        OpenAI = import_module("openai").OpenAI
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            response_format={"type": "json_object"},
            temperature=0.4,
            messages=[
                {"role": "system", "content": "You return structured JSON only."},
                {"role": "user", "content": prompt},
            ],
        )
        content = response.choices[0].message.content
        payload = json.loads(content)
        return {"provider": "openai", "tasks": payload.get("tasks", [])}
    except Exception:
        return dummy_goal_breakdown(goal_title, goal_description)
