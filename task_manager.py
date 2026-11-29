"""Task management logic for the To-Do List Manager."""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional

VALID_PRIORITIES = ("Low", "Medium", "High")


def _coerce_id(task_id) -> Optional[int]:
    try:
        return int(task_id)
    except (ValueError, TypeError):
        return None


def _next_id(tasks: List[dict]) -> int:
    if not tasks:
        return 1
    return max((_coerce_id(t.get("id", 0)) or 0) for t in tasks) + 1


def add_task(tasks: List[dict], title, description="", priority="Medium",
              due_date=None, tags=None) -> dict:
    """Create and append a new task. Returns the created task dict."""
    title = (title or "").strip()
    if not title:
        raise ValueError("Task title cannot be empty.")

    priority = (priority or "Medium").strip().capitalize()
    if priority not in VALID_PRIORITIES:
        raise ValueError(
            f"Invalid priority '{priority}'. Choose Low, Medium, or High."
        )

    if due_date:
        due_date = due_date.strip()
        if due_date:
            try:
                datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError as exc:
                raise ValueError(
                    "Due date must be in YYYY-MM-DD format."
                ) from exc
        else:
            due_date = None
    else:
        due_date = None

    tag_list = []
    if tags:
        if isinstance(tags, str):
            tag_list = [t.strip() for t in tags.split(",") if t.strip()]
        else:
            tag_list = [str(t).strip() for t in tags if str(t).strip()]

    task = {
        "id": _next_id(tasks),
        "title": title,
        "description": (description or "").strip(),
        "completed": False,
        "priority": priority,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "due_date": due_date,
        "tags": tag_list,
    }
    tasks.append(task)
    return task


def find_task(tasks: List[dict], task_id) -> Optional[dict]:
    """Find a task by id, or None if not found."""
    target = _coerce_id(task_id)
    if target is None:
        return None
    for task in tasks:
        if _coerce_id(task.get("id")) == target:
            return task
    return None


def mark_task_completed(tasks: List[dict], task_id) -> Optional[dict]:
    """Mark a task as completed. Returns the task or None if not found."""
    task = find_task(tasks, task_id)
    if task is None:
        return None
    task["completed"] = True
    return task


def delete_task(tasks: List[dict], task_id) -> bool:
    """Delete a task by id. Returns True if deleted."""
    target = _coerce_id(task_id)
    if target is None:
        return False
    for index, task in enumerate(tasks):
        if _coerce_id(task.get("id")) == target:
            del tasks[index]
            return True
    return False


def search_tasks(tasks: List[dict], keyword) -> List[dict]:
    """Search tasks by keyword in title, description, and tags."""
    keyword = (keyword or "").strip().lower()
    if not keyword:
        return list(tasks)
    results = []
    for task in tasks:
        haystack = " ".join([
            str(task.get("title", "")),
            str(task.get("description", "")),
            " ".join(task.get("tags") or []),
        ]).lower()
        if keyword in haystack:
            results.append(task)
    return results


def filter_pending(tasks: List[dict]) -> List[dict]:
    return [t for t in tasks if not t.get("completed", False)]


def filter_completed(tasks: List[dict]) -> List[dict]:
    return [t for t in tasks if t.get("completed", False)]


def get_statistics(tasks: List[dict]) -> dict:
    total = len(tasks)
    completed = sum(1 for t in tasks if t.get("completed", False))
    pending = total - completed
    by_priority = {p: 0 for p in VALID_PRIORITIES}
    for t in tasks:
        p = t.get("priority", "Medium")
        if p in by_priority:
            by_priority[p] += 1
    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "by_priority": by_priority,
    }


def format_task(task: dict) -> str:
    """Format a single task for display."""
    status = "DONE" if task.get("completed") else "PENDING"
    due = task.get("due_date") or "-"
    tags = ", ".join(task.get("tags") or []) or "-"
    return (
        f"[{task.get('id')}] {task.get('title')}  "
        f"({task.get('priority')}) [{status}] due:{due} tags:{tags}"
    )
