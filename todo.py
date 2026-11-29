"""To-Do List Manager - a menu-driven CLI task manager with JSON storage."""

from __future__ import annotations

import os
import sys

from storage import load_tasks, save_tasks, ensure_data_file
from task_manager import (
    add_task, find_task, mark_task_completed, delete_task, search_tasks,
    filter_pending, filter_completed, get_statistics, format_task,
    VALID_PRIORITIES,
)

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")


def print_header() -> None:
    print("=" * 55)
    print("            TO-DO LIST MANAGER")
    print("=" * 55)


def print_menu() -> None:
    print()
    print("Choose an option:")
    print("  1. Add Task")
    print("  2. View All Tasks")
    print("  3. Mark Task as Completed")
    print("  4. Delete Task")
    print("  5. Search Tasks")
    print("  6. View Pending Tasks")
    print("  7. View Completed Tasks")
    print("  8. Exit")
    print()


def view_tasks(tasks, title="Tasks") -> None:
    print()
    print(f"--- {title} ---")
    if not tasks:
        print("No tasks found.")
        return
    for task in tasks:
        print(format_task(task))
    stats = get_statistics(tasks if title == "All Tasks" else None) if False else None
    print(f"Total shown: {len(tasks)}")


def prompt_add(tasks) -> None:
    print()
    title = input("Task title: ").strip()
    if not title:
        print("Error: Task title cannot be empty.")
        return
    description = input("Description (optional): ").strip()
    priority = input(f"Priority (Low/Medium/High) [default Medium]: ").strip() or "Medium"
    due_date = input("Due date YYYY-MM-DD (optional): ").strip() or None
    tags_raw = input("Tags comma-separated (optional): ").strip()
    tags = [t.strip() for t in tags_raw.split(",")] if tags_raw else None
    try:
        task = add_task(tasks, title, description=description, priority=priority,
                        due_date=due_date, tags=tags)
    except ValueError as exc:
        print(f"Error: {exc}")
        return
    if save_tasks(DATA_FILE, tasks):
        print(f"Task added successfully (ID {task['id']}).")
    else:
        print("Error: Could not save tasks to file.")


def prompt_complete(tasks) -> None:
    tid = input("Enter task ID to mark completed: ").strip()
    task = mark_task_completed(tasks, tid)
    if task is None:
        print("Error: Task ID not found.")
        return
    if save_tasks(DATA_FILE, tasks):
        print(f"Task {task['id']} marked as completed.")
    else:
        print("Error: Could not save tasks to file.")


def prompt_delete(tasks) -> None:
    tid = input("Enter task ID to delete: ").strip()
    confirm = input(f"Delete task {tid}? (y/n): ").strip().lower()
    if confirm not in ("y", "yes"):
        print("Cancelled.")
        return
    if delete_task(tasks, tid):
        if save_tasks(DATA_FILE, tasks):
            print("Task deleted successfully.")
        else:
            print("Error: Could not save tasks to file.")
    else:
        print("Error: Task ID not found.")


def prompt_search(tasks) -> None:
    keyword = input("Search keyword: ").strip()
    results = search_tasks(tasks, keyword)
    view_tasks(results, title=f"Search results for '{keyword}'")


def main() -> None:
    print_header()
    ensure_data_file(DATA_FILE)
    tasks = load_tasks(DATA_FILE)
    print(f"Loaded {len(tasks)} task(s) from storage.")

    while True:
        print_menu()
        choice = input("Enter choice (1-8): ").strip()

        if choice == "1":
            prompt_add(tasks)
        elif choice == "2":
            view_tasks(tasks, title="All Tasks")
            stats = get_statistics(tasks)
            print()
            print("Statistics:")
            print(f"  Total: {stats['total']}  Completed: {stats['completed']}  "
                  f"Pending: {stats['pending']}")
            print(f"  By priority: {stats['by_priority']}")
        elif choice == "3":
            prompt_complete(tasks)
        elif choice == "4":
            prompt_delete(tasks)
        elif choice == "5":
            prompt_search(tasks)
        elif choice == "6":
            view_tasks(filter_pending(tasks), title="Pending Tasks")
        elif choice == "7":
            view_tasks(filter_completed(tasks), title="Completed Tasks")
        elif choice == "8":
            print("Saving and exiting. Goodbye!")
            save_tasks(DATA_FILE, tasks)
            break
        else:
            print("Invalid choice. Please enter 1-8.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting. Goodbye!")
        sys.exit(0)
