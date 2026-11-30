"""Data persistence module supporting JSON and CSV formats with self-healing recovery."""

import csv
import json
import os
from typing import List, Tuple
from src.models import Reminder


class StorageManager:
    """Manages loading and saving reminders to JSON and CSV with error recovery."""

    def __init__(self, json_path: str = "data/reminders.json", csv_path: str = "data/reminders.csv"):
        self.json_path = json_path
        self.csv_path = csv_path
        self._ensure_directories()
        self.initialize_storage_if_missing()

    def _ensure_directories(self) -> None:
        """Ensures parent directories exist."""
        for path in (self.json_path, self.csv_path):
            dir_name = os.path.dirname(path)
            if dir_name and not os.path.exists(dir_name):
                os.makedirs(dir_name, exist_ok=True)

    def initialize_storage_if_missing(self) -> None:
        """Creates empty templates if storage files do not exist."""
        if not os.path.exists(self.json_path):
            self.save_json([])

        if not os.path.exists(self.csv_path):
            self.save_csv([])

    def load_json(self) -> Tuple[List[Reminder], List[str]]:
        """
        Loads reminders from JSON file.
        Self-heals if file is corrupted, malformed, or missing.
        Returns: (reminders_list, error_logs)
        """
        errors = []
        reminders = []
        
        if not os.path.exists(self.json_path):
            self.save_json([])
            return [], ["JSON file not found. Created fresh empty database."]

        try:
            with open(self.json_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    return [], []
                data = json.loads(content)
                if not isinstance(data, list):
                    raise ValueError("JSON root must be a list of reminder objects.")

                for idx, item in enumerate(data):
                    try:
                        if isinstance(item, dict):
                            reminders.append(Reminder.from_dict(item))
                        else:
                            errors.append(f"Skipped invalid item at index {idx}: not a JSON object.")
                    except Exception as ex:
                        errors.append(f"Error parsing record at index {idx}: {ex}")

        except (json.JSONDecodeError, ValueError) as ex:
            # Self-healing: backup corrupt file and create fresh one
            backup_path = f"{self.json_path}.corrupt.bak"
            try:
                if os.path.exists(self.json_path):
                    os.replace(self.json_path, backup_path)
            except OSError:
                pass
            self.save_json([])
            errors.append(f"Corrupted JSON detected ({ex}). Backed up to {backup_path} and created clean database.")
        except Exception as ex:
            errors.append(f"Unexpected error loading JSON: {ex}")

        return reminders, errors

    def save_json(self, reminders: List[Reminder]) -> bool:
        """Saves reminders list to JSON file atomically."""
        try:
            temp_path = f"{self.json_path}.tmp"
            data = [r.to_dict() for r in reminders]
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            os.replace(temp_path, self.json_path)
            return True
        except Exception as ex:
            print(f"[Error saving JSON]: {ex}")
            return False

    def load_csv(self) -> Tuple[List[Reminder], List[str]]:
        """
        Loads reminders from CSV file.
        Returns: (reminders_list, error_logs)
        """
        errors = []
        reminders = []

        if not os.path.exists(self.csv_path):
            self.save_csv([])
            return [], ["CSV file not found. Created fresh template."]

        try:
            with open(self.csv_path, "r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                expected_fields = {"id", "title", "due_date"}
                if not reader.fieldnames or not expected_fields.issubset(set(reader.fieldnames)):
                    backup_path = f"{self.csv_path}.corrupt.bak"
                    os.replace(self.csv_path, backup_path)
                    self.save_csv([])
                    return [], [f"CSV header missing required fields. Backed up to {backup_path}."]

                for row_num, row in enumerate(reader, start=2):
                    try:
                        reminders.append(Reminder.from_dict(row))
                    except Exception as ex:
                        errors.append(f"Error parsing CSV row {row_num}: {ex}")
        except Exception as ex:
            errors.append(f"Unexpected error reading CSV: {ex}")

        return reminders, errors

    def save_csv(self, reminders: List[Reminder]) -> bool:
        """Saves reminders list to CSV file atomically."""
        fieldnames = ["id", "title", "description", "due_date", "category", "priority", "status", "created_at", "completed_at"]
        try:
            temp_path = f"{self.csv_path}.tmp"
            with open(temp_path, "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for r in reminders:
                    writer.writerow(r.to_dict())
            os.replace(temp_path, self.csv_path)
            return True
        except Exception as ex:
            print(f"[Error saving CSV]: {ex}")
            return False

    def sync_all(self, reminders: List[Reminder]) -> bool:
        """Saves to both JSON and CSV storage simultaneously."""
        j_ok = self.save_json(reminders)
        c_ok = self.save_csv(reminders)
        return j_ok and c_ok
