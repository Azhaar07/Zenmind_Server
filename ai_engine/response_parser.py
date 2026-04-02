from __future__ import annotations


def normalize_task_items(items):
    normalized = []
    for item in items:
        normalized.append(
            {
                "title": item.get("title", "Untitled task"),
                "description": item.get("description", ""),
                "priority": min(max(int(item.get("priority", 3)), 1), 5),
                "deadline_offset_days": int(item.get("deadline_offset_days", 1)),
                "estimated_time": max(int(item.get("estimated_time", 30)), 15),
                "energy_level": item.get("energy_level", "medium"),
                "status": item.get("status", "pending"),
            }
        )
    return normalized

