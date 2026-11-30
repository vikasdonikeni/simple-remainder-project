"""Core Business Logic Engine for Simple Reminder List."""

from datetime import datetime
from typing import List, Optional, Dict, Any
from src.models import Reminder, Priority, Status, ReminderCategory
from src.storage import StorageManager
from src.validation import validate_title, validate_description, validate_date_string


class ReminderEngine:
    """Encapsulates CRUD operations, searching, filtering, and threshold alerts."""

    def __init__(self, storage: Optional[StorageManager] = None):
        self.storage = storage or StorageManager()
        self.reminders: List[Reminder] = []
        self.reload()

    def reload(self) -> List[str]:
        """Loads reminders from JSON (primary) with fallback/sync to CSV."""
        reminders, errors = self.storage.load_json()
        if not reminders and os_file_empty(self.storage.json_path):
            # Try CSV if JSON was empty/missing
            csv_reminders, csv_errors = self.storage.load_csv()
            if csv_reminders:
                reminders = csv_reminders
                errors.extend(csv_errors)
                self.storage.save_json(reminders)
        self.reminders = reminders
        return errors

    def save(self) -> bool:
        """Persists current state to both JSON and CSV."""
        return self.storage.sync_all(self.reminders)

    # --- CRUD Operations ---

    def add_reminder(
        self,
        title: str,
        due_date: str,
        category: str = "Other",
        priority: str = "Medium",
        description: str = "",
        allow_past: bool = False
    ) -> Tuple_Result:
        """Adds a new reminder with defensive validation."""
        v_title, err_title = validate_title(title)
        if not v_title:
            return False, err_title, None

        v_desc, err_desc = validate_description(description)
        if not v_desc:
            return False, err_desc, None

        v_date, dt, err_date = validate_date_string(due_date, allow_past=allow_past)
        if not v_date:
            return False, err_date, None

        cat = ReminderCategory.from_str(category).value
        prio = Priority.from_str(priority).value

        reminder = Reminder(
            title=err_title,
            description=err_desc,
            due_date=due_date.strip(),
            category=cat,
            priority=prio,
            status=Status.PENDING.value
        )
        self.reminders.append(reminder)
        self.save()
        return True, "Reminder added successfully.", reminder

    def update_reminder(
        self,
        reminder_id: str,
        title: Optional[str] = None,
        due_date: Optional[str] = None,
        category: Optional[str] = None,
        priority: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[str] = None
    ) -> Tuple_Result:
        """Updates an existing reminder."""
        reminder = self.get_reminder(reminder_id)
        if not reminder:
            return False, f"Reminder with ID '{reminder_id}' not found.", None

        if title is not None:
            v_title, err_title = validate_title(title)
            if not v_title:
                return False, err_title, None
            reminder.title = err_title

        if description is not None:
            v_desc, err_desc = validate_description(description)
            if not v_desc:
                return False, err_desc, None
            reminder.description = err_desc

        if due_date is not None:
            v_date, dt, err_date = validate_date_string(due_date, allow_past=True)
            if not v_date:
                return False, err_date, None
            reminder.due_date = due_date.strip()

        if category is not None:
            reminder.category = ReminderCategory.from_str(category).value

        if priority is not None:
            reminder.priority = Priority.from_str(priority).value

        if status is not None:
            clean_status = Status.from_str(status).value
            if clean_status == Status.COMPLETED.value:
                reminder.mark_completed()
            else:
                reminder.mark_pending()

        self.save()
        return True, "Reminder updated successfully.", reminder

    def delete_reminder(self, reminder_id: str) -> Tuple_Result:
        """Deletes a reminder by ID."""
        for idx, r in enumerate(self.reminders):
            if r.id == reminder_id:
                deleted = self.reminders.pop(idx)
                self.save()
                return True, f"Reminder '{deleted.title}' deleted.", deleted
        return False, f"Reminder with ID '{reminder_id}' not found.", None

    def toggle_status(self, reminder_id: str) -> Tuple_Result:
        """Toggles between Pending and Completed."""
        reminder = self.get_reminder(reminder_id)
        if not reminder:
            return False, f"Reminder with ID '{reminder_id}' not found.", None
        if reminder.is_completed:
            reminder.mark_pending()
        else:
            reminder.mark_completed()
        self.save()
        return True, f"Status changed to {reminder.status}.", reminder

    def get_reminder(self, reminder_id: str) -> Optional[Reminder]:
        """Finds a reminder by ID."""
        for r in self.reminders:
            if r.id.lower() == reminder_id.strip().lower():
                return r
        return None

    # --- Query & Search Engine ---

    def query_reminders(
        self,
        keyword: Optional[str] = None,
        category: Optional[str] = None,
        priority: Optional[str] = None,
        status_filter: Optional[str] = None,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        sort_by: str = "due_date",
        sort_asc: bool = True
    ) -> List[Reminder]:
        """
        Comprehensive search and filtering algorithm.
        status_filter can be: 'All', 'Pending', 'Completed', 'Overdue', 'Due Today', 'Upcoming', 'Future'
        """
        results = list(self.reminders)
        now = datetime.now()

        # Keyword filter (title or description)
        if keyword:
            kw = keyword.strip().lower()
            results = [r for r in results if kw in r.title.lower() or kw in r.description.lower()]

        # Category filter
        if category and category.lower() != "all":
            results = [r for r in results if r.category.lower() == category.lower()]

        # Priority filter
        if priority and priority.lower() != "all":
            results = [r for r in results if r.priority.lower() == priority.lower()]

        # Status filter
        if status_filter and status_filter.lower() != "all":
            s_clean = status_filter.strip().lower()
            if s_clean in ("pending", "completed"):
                results = [r for r in results if r.status.lower() == s_clean]
            else:
                # Dynamic status filter
                results = [r for r in results if r.dynamic_status(now).lower() == s_clean]

        # Date range filter
        if from_date:
            ok, f_dt, _ = validate_date_string(from_date)
            if ok and f_dt:
                results = [r for r in results if r.parsed_due_datetime and r.parsed_due_datetime >= f_dt.replace(hour=0, minute=0, second=0)]

        if to_date:
            ok, t_dt, _ = validate_date_string(to_date)
            if ok and t_dt:
                results = [r for r in results if r.parsed_due_datetime and r.parsed_due_datetime <= t_dt.replace(hour=23, minute=59, second=59)]

        # Sorting
        def sort_key(item: Reminder):
            if sort_by == "due_date":
                dt = item.parsed_due_datetime
                return dt or datetime.max
            elif sort_by == "priority":
                prio_order = {"urgent": 4, "high": 3, "medium": 2, "low": 1}
                return prio_order.get(item.priority.lower(), 0)
            elif sort_by == "title":
                return item.title.lower()
            elif sort_by == "created_at":
                return item.created_at
            elif sort_by == "urgency":
                # Combined urgency score
                days = item.days_until_due(now)
                prio_order = {"urgent": 4, "high": 3, "medium": 2, "low": 1}
                p_score = prio_order.get(item.priority.lower(), 2)
                # Lower days and higher priority = higher urgency
                return (days, -p_score)
            return item.due_date

        results.sort(key=sort_key, reverse=not sort_asc if sort_by != "priority" else sort_asc)
        return results

    # --- Threshold Warning Indicators ---

    def get_threshold_warnings(self) -> List[Dict[str, Any]]:
        """
        Identifies critical threshold conditions:
        1. Overdue items (especially High and Urgent priority)
        2. Imminent deadlines (due in < 24 hours)
        """
        warnings = []
        now = datetime.now()

        for r in self.reminders:
            if r.is_completed:
                continue

            due_dt = r.parsed_due_datetime
            if not due_dt:
                warnings.append({
                    "level": "ERROR",
                    "reminder": r,
                    "message": f"Malformed due date for '{r.title}' (ID: {r.id})"
                })
                continue

            # Overdue check
            if due_dt < now:
                hours_past = (now - due_dt).total_seconds() / 3600.0
                level = "CRITICAL" if r.priority in (Priority.URGENT.value, Priority.HIGH.value) else "WARNING"
                warnings.append({
                    "level": level,
                    "reminder": r,
                    "message": f"OVERDUE by {round(hours_past, 1)}h: '{r.title}' [{r.priority}]"
                })
            # Imminent check (< 24 hours)
            elif (due_dt - now).total_seconds() <= 86400:
                hours_left = (due_dt - now).total_seconds() / 3600.0
                warnings.append({
                    "level": "URGENT_SOON",
                    "reminder": r,
                    "message": f"DUE SOON in {round(hours_left, 1)}h: '{r.title}' [{r.priority}]"
                })

        return warnings


def os_file_empty(path: str) -> bool:
    import os
    return not os.path.exists(path) or os.path.getsize(path) == 0


Tuple_Result = tuple[bool, str, Optional[Reminder]]
