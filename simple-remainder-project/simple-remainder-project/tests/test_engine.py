"""Automated test suite for Simple Reminder List.
Tests core models, validation, storage self-healing, engine CRUD, query filters, analytics, export, and import.
"""

import os
import unittest
import tempfile
import shutil
from datetime import datetime, timedelta

from src.models import Reminder, Priority, Status, ReminderCategory
from src.validation import (
    validate_title,
    validate_description,
    validate_date_string,
    validate_priority,
    validate_category,
    sanitize_string
)
from src.storage import StorageManager
from src.engine import ReminderEngine
from src.analytics import ExecutiveAnalytics
from src.exporter import Exporter
from src.importer import BulkImporter


class TestValidation(unittest.TestCase):
    """Tests defensive input validation routines."""

    def test_sanitize_string(self):
        self.assertEqual(sanitize_string("  hello world  \t"), "hello world")
        self.assertEqual(sanitize_string("bad\x00chars\x1fhere"), "badcharshere")
        self.assertEqual(sanitize_string(""), "")

    def test_validate_title(self):
        # Blank / whitespace
        ok, msg = validate_title("   ")
        self.assertFalse(ok)
        self.assertIn("cannot be blank", msg)

        # Too short (< 2 chars)
        ok, msg = validate_title("a")
        self.assertFalse(ok)
        self.assertIn("at least 2", msg)

        # Valid title
        ok, title = validate_title("Complete Math Assignment")
        self.assertTrue(ok)
        self.assertEqual(title, "Complete Math Assignment")

        # Exceeds max length
        ok, msg = validate_title("x" * 105)
        self.assertFalse(ok)

    def test_validate_date_string(self):
        # Valid standard formats
        ok, dt, _ = validate_date_string("2026-12-25")
        self.assertTrue(ok)
        self.assertEqual(dt.year, 2026)
        self.assertEqual(dt.month, 12)
        self.assertEqual(dt.day, 25)

        ok, dt, _ = validate_date_string("2026-12-25 14:30")
        self.assertTrue(ok)
        self.assertEqual(dt.hour, 14)
        self.assertEqual(dt.minute, 30)

        # Invalid date format
        ok, dt, err = validate_date_string("25/12/2026")
        self.assertFalse(ok)
        self.assertIn("Invalid date format", err)

        # Out-of-bounds year
        ok, dt, err = validate_date_string("1899-01-01")
        self.assertFalse(ok)
        self.assertIn("out of realistic range", err)

        # Disallow past date
        yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        ok, dt, err = validate_date_string(yesterday, allow_past=False)
        self.assertFalse(ok)
        self.assertIn("past", err)


class TestStorageSelfHealing(unittest.TestCase):
    """Tests persistence, missing file recovery, and corrupted file self-healing."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.json_path = os.path.join(self.test_dir, "test_reminders.json")
        self.csv_path = os.path.join(self.test_dir, "test_reminders.csv")
        self.storage = StorageManager(json_path=self.json_path, csv_path=self.csv_path)

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_missing_files_auto_created(self):
        self.assertTrue(os.path.exists(self.json_path))
        self.assertTrue(os.path.exists(self.csv_path))
        reminders, errors = self.storage.load_json()
        self.assertEqual(len(reminders), 0)

    def test_json_roundtrip(self):
        r = Reminder(id="TEST-01", title="Unit Test Task", due_date="2026-12-31 23:59")
        self.storage.save_json([r])

        loaded, errors = self.storage.load_json()
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0].id, "TEST-01")
        self.assertEqual(loaded[0].title, "Unit Test Task")

    def test_corrupted_json_self_healing(self):
        # Deliberately corrupt JSON file
        with open(self.json_path, "w", encoding="utf-8") as f:
            f.write("{ invalid json content :::")

        loaded, errors = self.storage.load_json()
        # Should gracefully self-heal without crashing
        self.assertEqual(len(loaded), 0)
        self.assertTrue(any("Corrupted JSON detected" in e for e in errors))
        # Corrupt file backed up
        self.assertTrue(os.path.exists(f"{self.json_path}.corrupt.bak"))
        # Fresh valid empty json created
        self.assertTrue(os.path.exists(self.json_path))


class TestEngineAndAnalytics(unittest.TestCase):
    """Tests core business logic, status transitions, search/query, and analytics."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.storage = StorageManager(
            json_path=os.path.join(self.test_dir, "reminders.json"),
            csv_path=os.path.join(self.test_dir, "reminders.csv")
        )
        self.engine = ReminderEngine(storage=self.storage)

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_crud_operations(self):
        # 1. Add
        future_date = (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d %H:%M")
        ok, msg, created = self.engine.add_reminder(
            title="Complete Engine Test",
            due_date=future_date,
            category="Academic",
            priority="High"
        )
        self.assertTrue(ok)
        self.assertIsNotNone(created)
        rem_id = created.id

        # 2. Read / Get
        fetched = self.engine.get_reminder(rem_id)
        self.assertIsNotNone(fetched)
        self.assertEqual(fetched.title, "Complete Engine Test")

        # 3. Toggle Status (Completed <-> Pending)
        ok, msg, toggled = self.engine.toggle_status(rem_id)
        self.assertTrue(ok)
        self.assertTrue(toggled.is_completed)
        self.assertIsNotNone(toggled.completed_at)

        self.engine.toggle_status(rem_id)
        self.assertFalse(self.engine.get_reminder(rem_id).is_completed)

        # 4. Update
        ok, msg, updated = self.engine.update_reminder(rem_id, title="Updated Title", priority="Urgent")
        self.assertTrue(ok)
        self.assertEqual(updated.title, "Updated Title")
        self.assertEqual(updated.priority, "Urgent")

        # 5. Delete
        ok, msg, deleted = self.engine.delete_reminder(rem_id)
        self.assertTrue(ok)
        self.assertIsNone(self.engine.get_reminder(rem_id))

    def test_dynamic_status_computation(self):
        now = datetime.now()
        overdue_r = Reminder(due_date=(now - timedelta(days=2)).strftime("%Y-%m-%d %H:%M"))
        today_r = Reminder(due_date=now.strftime("%Y-%m-%d 23:59"))
        upcoming_r = Reminder(due_date=(now + timedelta(days=3)).strftime("%Y-%m-%d 12:00"))
        future_r = Reminder(due_date=(now + timedelta(days=15)).strftime("%Y-%m-%d 12:00"))

        self.assertEqual(overdue_r.dynamic_status(now), "Overdue")
        self.assertEqual(today_r.dynamic_status(now), "Due Today")
        self.assertEqual(upcoming_r.dynamic_status(now), "Upcoming")
        self.assertEqual(future_r.dynamic_status(now), "Future")

        overdue_r.mark_completed()
        self.assertEqual(overdue_r.dynamic_status(now), "Completed")

    def test_query_and_search(self):
        now = datetime.now()
        r1 = Reminder(title="Biology Lab Report", category="Academic", priority="High", due_date=(now + timedelta(days=2)).strftime("%Y-%m-%d"))
        r2 = Reminder(title="Chemistry Assignment", category="Academic", priority="Low", due_date=(now + timedelta(days=5)).strftime("%Y-%m-%d"))
        r3 = Reminder(title="Pay Electric Bill", category="Finance", priority="Urgent", due_date=(now - timedelta(days=1)).strftime("%Y-%m-%d"))
        self.engine.reminders = [r1, r2, r3]

        # Keyword search
        results = self.engine.query_reminders(keyword="lab")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].title, "Biology Lab Report")

        # Category filter
        results = self.engine.query_reminders(category="Academic")
        self.assertEqual(len(results), 2)

        # Status filter (Overdue)
        results = self.engine.query_reminders(status_filter="Overdue")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].title, "Pay Electric Bill")

    def test_executive_summary_analytics(self):
        now = datetime.now()
        r1 = Reminder(title="Task 1", category="Academic", priority="Urgent", due_date=(now - timedelta(days=1)).strftime("%Y-%m-%d"))
        r2 = Reminder(title="Task 2", category="Work", priority="High", due_date=now.strftime("%Y-%m-%d"))
        r3 = Reminder(title="Task 3", category="Work", priority="Low", due_date=(now + timedelta(days=3)).strftime("%Y-%m-%d"), status="Completed")
        
        summary = ExecutiveAnalytics.generate_summary([r1, r2, r3])
        self.assertEqual(summary["total_records"], 3)
        self.assertEqual(summary["completed_count"], 1)
        self.assertEqual(summary["pending_count"], 2)
        self.assertEqual(summary["overdue_count"], 1)
        self.assertEqual(summary["completion_rate_pct"], 33.3)


class TestExporterAndImporter(unittest.TestCase):
    """Tests multi-format exporting and bulk CSV import with row-by-row error logging."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.exporter = Exporter(export_dir=self.test_dir)

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_exports(self):
        r = Reminder(id="EXP-1", title="Export Test Reminder", due_date="2026-12-10 15:00")
        md_file = os.path.join(self.test_dir, "test_report.md")
        txt_file = os.path.join(self.test_dir, "test_audit.txt")
        csv_file = os.path.join(self.test_dir, "test_export.csv")

        self.exporter.export_markdown([r], filepath=md_file)
        self.exporter.export_audit_log([r], filepath=txt_file)
        self.exporter.export_csv([r], filepath=csv_file)

        self.assertTrue(os.path.exists(md_file))
        self.assertTrue(os.path.exists(txt_file))
        self.assertTrue(os.path.exists(csv_file))

        with open(md_file, "r", encoding="utf-8") as f:
            content = f.read()
            self.assertIn("Simple Reminder List - Executive Summary Report", content)
            self.assertIn("Export Test Reminder", content)

    def test_bulk_csv_import_with_errors(self):
        csv_path = os.path.join(self.test_dir, "legacy_import.csv")
        err_log_path = os.path.join(self.test_dir, "import_errors.log")

        # CSV containing 1 valid row, 1 row with empty title, 1 row with malformed date
        with open(csv_path, "w", encoding="utf-8") as f:
            f.write("title,due_date,category,priority\n")
            f.write("Valid Task,2026-12-25 18:00,Work,High\n")
            f.write(",2026-12-25,Work,Low\n")  # Blank title
            f.write("Broken Date Task,not-a-date,Personal,Medium\n")  # Malformed date

        valid_reminders, errors, summary = BulkImporter.import_csv(csv_path, error_log_path=err_log_path)
        self.assertEqual(len(valid_reminders), 1)
        self.assertEqual(len(errors), 2)
        self.assertEqual(valid_reminders[0].title, "Valid Task")
        self.assertTrue(os.path.exists(err_log_path))


if __name__ == "__main__":
    unittest.main()
