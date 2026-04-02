def build_goal_to_tasks_prompt(goal_title: str, goal_description: str = "") -> str:
    return (
        "You are an AI productivity strategist. Break the goal into 5-7 practical tasks. "
        "Return JSON with a 'tasks' array. Each task must include title, description, priority "
        "(1-5), deadline_offset_days, estimated_time, energy_level, and status.\n"
        f"Goal: {goal_title}\n"
        f"Description: {goal_description or 'No extra context provided.'}"
    )

