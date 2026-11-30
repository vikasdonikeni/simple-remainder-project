"""Bulk Dataset Import Module with schema validation and row-by-row error logging."""

import csv
import os
from datetime import datetime
from typing import Tuple, List, Dict, Any
from src.models import Reminder, ReminderCategory, Priority, Status
from src.validation import validate_title, validate_date_string, sanitize_string


class BulkImporter:
    """Ingests legacy CSV datasets with defensive validation and error logging."""

    @staticmethod
    def import_csv(
        filepath: str,
        error_log_path: str = "exports/import_errors.log"
    ) -> Tuple[List[Reminder], List[Dict[str, Any]], str]:
        """
        Parses a CSV file and validates each row defensively.
        Returns:
            - valid_reminders: List of cleanly parsed Reminder instances
            - error_records: List of dicts describing rows with errors
            - summary_report: Human-readable summary string
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Source CSV file not found: {filepath}")

        valid_reminders: List[Reminder] = []
        error_records: List[Dict[str, Any]] = []

        with open(filepath, "r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            headers = [h.strip().lower() for h in (reader.fieldnames or [])]

            # Header validation
            if not headers:
                raise ValueError("CSV file is completely empty or header row is missing.")

            # Look for required columns (tolerant to case variations)
            col_map = {}
            for original in (reader.fieldnames or []):
                clean_h = original.strip().lower()
                if clean_h in ("title", "name", "task", "reminder"):
                    col_map["title"] = original
                elif clean_h in ("due_date", "date", "deadline", "due"):
                    col_map["due_date"] = original
                elif clean_h in ("category", "cat", "domain"):
                    col_map["category"] = original
                elif clean_h in ("priority", "prio", "urgency"):
                    col_map["priority"] = original
                elif clean_h in ("description", "desc", "notes", "details"):
                    col_map["description"] = original
                elif clean_h in ("status", "state"):
                    col_map["status"] = original
                elif clean_h in ("id", "identifier"):
                    col_map["id"] = original

            if "title" not in col_map or "due_date" not in col_map:
                raise ValueError("CSV missing essential columns: 'title' and 'due_date' are required.")

            for row_num, row in enumerate(reader, start=2):
                raw_title = row.get(col_map.get("title", ""), "")
                raw_date = row.get(col_map.get("due_date", ""), "")
                raw_cat = row.get(col_map.get("category", ""), "Other")
                raw_prio = row.get(col_map.get("priority", ""), "Medium")
                raw_desc = row.get(col_map.get("description", ""), "")
                raw_status = row.get(col_map.get("status", ""), "Pending")
                raw_id = row.get(col_map.get("id", ""), "")

                # Defensive row validation
                row_errors = []

                # Validate title
                ok_title, clean_title = validate_title(raw_title)
                if not ok_title:
                    row_errors.append(f"Title: {clean_title}")

                # Validate date
                ok_date, dt, err_date = validate_date_string(raw_date, allow_past=True)
                if not ok_date:
                    row_errors.append(f"Due Date: {err_date}")

                if row_errors:
                    error_records.append({
                        "row_number": row_num,
                        "raw_data": row,
                        "errors": row_errors
                    })
                else:
                    reminder = Reminder(
                        id=sanitize_string(raw_id) or Reminder().id,
                        title=clean_title,
                        description=sanitize_string(raw_desc),
                        due_date=sanitize_string(raw_date),
                        category=ReminderCategory.from_str(raw_cat).value,
                        priority=Priority.from_str(raw_prio).value,
                        status=Status.from_str(raw_status).value
                    )
                    valid_reminders.append(reminder)

        # Write error log if errors were encountered
        os.makedirs(os.path.dirname(error_log_path) or ".", exist_ok=True)
        if error_records:
            with open(error_log_path, "w", encoding="utf-8") as elog:
                elog.write(f"=== BULK IMPORT ERROR LOG ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
                elog.write(f"Source File: {filepath}\n")
                elog.write(f"Total Rows Attempted: {len(valid_reminders) + len(error_records)}\n")
                elog.write(f"Failed Rows: {len(error_records)}\n\n")
                for err in error_records:
                    elog.write(f"[Row {err['row_number']}] Issues: {', '.join(err['errors'])}\n")
                    elog.write(f"  Raw Row: {err['raw_data']}\n")
        elif os.path.exists(error_log_path):
            # Clean previous error log
            try:
                os.remove(error_log_path)
            except OSError:
                pass

        summary_report = (
            f"Import complete: {len(valid_reminders)} records successfully imported, "
            f"{len(error_records)} invalid rows rejected."
        )
        if error_records:
            summary_report += f" Error details logged to '{error_log_path}'."

        return valid_reminders, error_records, summary_report
