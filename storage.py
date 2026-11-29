"""Storage helpers for the To-Do List Manager (JSON persistence)."""

from __future__ import annotations

import json
import os
from typing import List


def load_tasks(filepath: str) -> List[dict]:
    """Load tasks from a JSON file.

    Returns an empty list if the file is missing, empty, or invalid.
    Never raises for expected file/JSON errors.
    """
    if not filepath:
        return []
    if not os.path.exists(filepath):
        return []
    try:
        with open(filepath, "r", encoding="utf-8") as handle:
            content = handle.read()
    except OSError:
        return []
    if not content.strip():
        return []
    try:
        data = json.loads(content)
    except (json.JSONDecodeError, ValueError):
        return []
    if not isinstance(data, list):
        return []
    # Keep only dict entries to be safe.
    return [item for item in data if isinstance(item, dict)]


def save_tasks(filepath: str, tasks: List[dict]) -> bool:
    """Save tasks to a JSON file. Returns True on success."""
    if not filepath:
        return False
    try:
        directory = os.path.dirname(os.path.abspath(filepath))
        if directory:
            os.makedirs(directory, exist_ok=True)
        tmp_path = filepath + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as handle:
            json.dump(tasks, handle, indent=2, ensure_ascii=False)
        os.replace(tmp_path, filepath)
        return True
    except OSError:
        # Clean up temp file if present.
        try:
            if os.path.exists(filepath + ".tmp"):
                os.remove(filepath + ".tmp")
        except OSError:
            pass
        return False


def ensure_data_file(filepath: str) -> None:
    """Create the data file if it does not exist."""
    if not os.path.exists(filepath):
        save_tasks(filepath, [])
