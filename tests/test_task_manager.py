"""Automated tests for the To-Do List Manager."""

import os
import sys
import tempfile
import unittest
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from task_manager import (
    add_task, find_task, mark_task_completed, delete_task, search_tasks,
    filter_pending, filter_completed, get_statistics, format_task,
    VALID_PRIORITIES,
)
from storage import load_tasks, save_tasks, ensure_data_file


class TestAddTask(unittest.TestCase):
    def test_add_basic(self):
        tasks = []
        t = add_task(tasks, "Buy milk")
        self.assertEqual(t["title"], "Buy milk")
        self.assertFalse(t["completed"])
        self.assertEqual(t["priority"], "Medium")
        self.assertEqual(len(tasks), 1)
        self.assertEqual(t["id"], 1)

    def test_unique_ids(self):
        tasks = []
        t1 = add_task(tasks, "A")
        t2 = add_task(tasks, "B")
        t3 = add_task(tasks, "C")
        ids = [t["id"] for t in tasks]
        self.assertEqual(len(set(ids)), 3)
        self.assertEqual(ids, [1, 2, 3])

    def test_unique_ids_after_delete(self):
        tasks = []
        add_task(tasks, "A")
        add_task(tasks, "B")
        delete_task(tasks, 1)
        t = add_task(tasks, "C")
        self.assertNotEqual(t["id"], 1)
        ids = [x["id"] for x in tasks]
        self.assertEqual(len(set(ids)), 2)

    def test_empty_title_raises(self):
        tasks = []
        with self.assertRaises(ValueError):
            add_task(tasks, "")
        with self.assertRaises(ValueError):
            add_task(tasks, "   ")

    def test_priority_validation(self):
        tasks = []
        t = add_task(tasks, "X", priority="high")
        self.assertEqual(t["priority"], "High")
        with self.assertRaises(ValueError):
            add_task(tasks, "Y", priority="Urgent")

    def test_due_date_validation(self):
        tasks = []
        t = add_task(tasks, "X", due_date="2025-12-31")
        self.assertEqual(t["due_date"], "2025-12-31")
        with self.assertRaises(ValueError):
            add_task(tasks, "Y", due_date="31-12-2025")

    def test_tags(self):
        tasks = []
        t = add_task(tasks, "X", tags="a, b ,c")
        self.assertEqual(t["tags"], ["a", "b", "c"])
        tasks2 = []
        t2 = add_task(tasks2, "Y", tags=["one", "two"])
        self.assertEqual(t2["tags"], ["one", "two"])

    def test_description(self):
        tasks = []
        t = add_task(tasks, "X", description="desc")
        self.assertEqual(t["description"], "desc")
        self.assertIn("created_at", t)


class TestFindAndComplete(unittest.TestCase):
    def setUp(self):
        self.tasks = []
        add_task(self.tasks, "A")
        add_task(self.tasks, "B")

    def test_find_task(self):
        self.assertIsNotNone(find_task(self.tasks, 1))
        self.assertIsNone(find_task(self.tasks, 99))
        self.assertIsNone(find_task(self.tasks, "abc"))

    def test_mark_completed(self):
        t = mark_task_completed(self.tasks, 1)
        self.assertIsNotNone(t)
        self.assertTrue(t["completed"])
        self.assertTrue(find_task(self.tasks, 1)["completed"])

    def test_mark_invalid_id(self):
        self.assertIsNone(mark_task_completed(self.tasks, 999))

    def test_coerce_id_string(self):
        self.assertIsNotNone(find_task(self.tasks, "1"))


class TestDelete(unittest.TestCase):
    def test_delete_valid(self):
        tasks = []
        add_task(tasks, "A")
        add_task(tasks, "B")
        self.assertTrue(delete_task(tasks, 1))
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["title"], "B")

    def test_delete_invalid(self):
        tasks = []
        add_task(tasks, "A")
        self.assertFalse(delete_task(tasks, 99))
        self.assertEqual(len(tasks), 1)

    def test_delete_coerce(self):
        tasks = []
        add_task(tasks, "A")
        self.assertTrue(delete_task(tasks, "1"))


class TestSearchFilter(unittest.TestCase):
    def setUp(self):
        self.tasks = []
        add_task(self.tasks, "Buy milk", description="grocery", tags="food")
        add_task(self.tasks, "Read book", priority="High")
        mark_task_completed(self.tasks, 1)

    def test_search_by_title(self):
        res = search_tasks(self.tasks, "milk")
        self.assertEqual(len(res), 1)

    def test_search_by_tag(self):
        res = search_tasks(self.tasks, "food")
        self.assertEqual(len(res), 1)

    def test_search_empty_returns_all(self):
        res = search_tasks(self.tasks, "")
        self.assertEqual(len(res), 2)

    def test_filter_pending(self):
        self.assertEqual(len(filter_pending(self.tasks)), 1)
        self.assertEqual(filter_pending(self.tasks)[0]["title"], "Read book")

    def test_filter_completed(self):
        self.assertEqual(len(filter_completed(self.tasks)), 1)
        self.assertEqual(filter_completed(self.tasks)[0]["title"], "Buy milk")


class TestStatistics(unittest.TestCase):
    def test_stats(self):
        tasks = []
        add_task(tasks, "A", priority="High")
        add_task(tasks, "B", priority="Low")
        mark_task_completed(tasks, 1)
        stats = get_statistics(tasks)
        self.assertEqual(stats["total"], 2)
        self.assertEqual(stats["completed"], 1)
        self.assertEqual(stats["pending"], 1)
        self.assertEqual(stats["by_priority"]["High"], 1)
        self.assertEqual(stats["by_priority"]["Low"], 1)


class TestStorage(unittest.TestCase):
    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "tasks.json")
            tasks = []
            add_task(tasks, "Hello")
            self.assertTrue(save_tasks(path, tasks))
            loaded = load_tasks(path)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0]["title"], "Hello")

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "nope.json")
            self.assertEqual(load_tasks(path), [])

    def test_empty_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "empty.json")
            with open(path, "w") as f:
                f.write("")
            self.assertEqual(load_tasks(path), [])

    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "bad.json")
            with open(path, "w") as f:
                f.write("{not json")
            self.assertEqual(load_tasks(path), [])

    def test_ensure_data_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "sub", "tasks.json")
            ensure_data_file(path)
            self.assertTrue(os.path.exists(path))
            self.assertEqual(load_tasks(path), [])

    def test_persistence_reopen(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "tasks.json")
            tasks = []
            add_task(tasks, "Persist me")
            save_tasks(path, tasks)
            # reopen
            tasks2 = load_tasks(path)
            self.assertEqual(len(tasks2), 1)
            self.assertEqual(tasks2[0]["title"], "Persist me")

    def test_load_non_list(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "x.json")
            with open(path, "w") as f:
                json.dump({"a": 1}, f)
            self.assertEqual(load_tasks(path), [])

    def test_save_failure_returns_false(self):
        # invalid path (directory as file) should fail gracefully
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "subdir")
            os.makedirs(path)
            # trying to save a file where a directory exists with same name
            target = path  # directory
            self.assertFalse(save_tasks(target, []))


if __name__ == "__main__":
    unittest.main()
