# To-Do List Manager

## Project Overview

A menu-driven command-line task manager with permanent JSON storage. Tasks
survive application restarts. Supports adding, viewing, completing, deleting,
searching, filtering, and basic statistics.

## Project Objectives

- Demonstrate file reading/writing with JSON.
- Separate storage and application logic into modules.
- Provide robust error handling for file and data issues.

## Features

- Add tasks with title, description, priority, due date, and tags.
- View all / pending / completed tasks.
- Mark tasks as completed.
- Delete tasks with confirmation.
- Search tasks by keyword.
- Filter pending and completed tasks.
- Task statistics (total, completed, pending, by priority).
- Unique task IDs; no accidental duplicates.
- Automatic creation of the JSON data file.
- Handles missing, empty, and invalid JSON files.

## Technologies Used

- Python 3 (standard library only: `json`, `os`, `datetime`).

## Python Concepts Demonstrated

- JSON serialization/deserialization.
- File I/O and error handling.
- Modular architecture (storage vs. logic vs. CLI).
- Lists and dictionaries.
- Functions with type hints.
- Date parsing/validation.

## Folder Structure

```
Project-03-To-Do-List-Manager/
    todo.py
    task_manager.py
    storage.py
    tasks.json
    README.md
    .gitignore
    tests/
        test_task_manager.py
```

## Prerequisites

- Python 3.8 or newer.

## Installation

No external dependencies.

## Execution

```bash
cd Project-03-To-Do-List-Manager
python todo.py
```

## Usage Examples

```
Choose an option:
  1. Add Task
  ...
Enter choice (1-8): 1
Task title: Buy milk
Description (optional): grocery
Priority (Low/Medium/High) [default Medium]: Medium
Due date YYYY-MM-DD (optional): 2025-12-31
Tags comma-separated (optional): food,home
Task added successfully (ID 1).
```

## Sample Terminal Output

Viewing tasks prints lines like:
`[1] Buy milk  (Medium) [PENDING] due:2025-12-31 tags:food, home`

## Testing Instructions

```bash
cd Project-03-To-Do-List-Manager
python -m unittest discover -s tests -v
```

## JSON Format

Each task is stored as an object with fields: `id`, `title`, `description`,
`completed`, `priority`, `created_at`, `due_date`, `tags`.

## Future Improvements

- Edit task details.
- Sort/filter by due date.
- Export to CSV.
- Recurring tasks.
