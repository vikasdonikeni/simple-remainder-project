"""Data models and enums for Simple Reminder List."""

from dataclasses import dataclass, asdict, field
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any
import uuid


class Priority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    URGENT = "Urgent"

    @classmethod
    def from_str(cls, value: str) -> "Priority":
        val_clean = value.strip().capitalize()
        for p in cls:
            if p.value.lower() == val_clean.lower():
                return p
        return cls.MEDIUM

    @property
    def weight(self) -> int:
        weights = {
            Priority.LOW: 1,
            Priority.MEDIUM: 2,
            Priority.HIGH: 3,
            Priority.URGENT: 4
        }
        return weights[self]


class Status(str, Enum):
    PENDING = "Pending"
    COMPLETED = "Completed"

    @classmethod
    def from_str(cls, value: str) -> "Status":
        val_clean = value.strip().capitalize()
        for s in cls:
            if s.value.lower() == val_clean.lower():
                return s
        return cls.PENDING


class ReminderCategory(str, Enum):
    ACADEMIC = "Academic"
    WORK = "Work"
    PERSONAL = "Personal"
    HEALTH = "Health"
    FINANCE = "Finance"
    OTHER = "Other"

    @classmethod
    def from_str(cls, value: str) -> "ReminderCategory":
        val_clean = value.strip().capitalize()
        for c in cls:
            if c.value.lower() == val_clean.lower():
                return c
        return cls.OTHER


@dataclass
class Reminder:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    title: str = ""
    description: str = ""
    due_date: str = ""  # ISO format string: YYYY-MM-DD or YYYY-MM-DD HH:MM
    category: str = ReminderCategory.OTHER.value
    priority: str = Priority.MEDIUM.value
    status: str = Status.PENDING.value
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    completed_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Reminder":
        return cls(
            id=str(data.get("id") or str(uuid.uuid4())[:8]),
            title=str(data.get("title", "")).strip(),
            description=str(data.get("description", "")).strip(),
            due_date=str(data.get("due_date", "")).strip(),
            category=ReminderCategory.from_str(str(data.get("category", "Other"))).value,
            priority=Priority.from_str(str(data.get("priority", "Medium"))).value,
            status=Status.from_str(str(data.get("status", "Pending"))).value,
            created_at=str(data.get("created_at") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            completed_at=data.get("completed_at")
        )

    @property
    def parsed_due_datetime(self) -> Optional[datetime]:
        """Parses due_date string into a datetime object."""
        date_str = self.due_date.strip()
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
            try:
                dt = datetime.strptime(date_str, fmt)
                if fmt == "%Y-%m-%d":
                    # Default end of day for date-only reminders
                    dt = dt.replace(hour=23, minute=59, second=59)
                return dt
            except ValueError:
                continue
        return None

    @property
    def is_completed(self) -> bool:
        return self.status == Status.COMPLETED.value

    def mark_completed(self) -> None:
        self.status = Status.COMPLETED.value
        self.completed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def mark_pending(self) -> None:
        self.status = Status.PENDING.value
        self.completed_at = None

    def dynamic_status(self, now: Optional[datetime] = None) -> str:
        """Returns: Completed, Overdue, Due Today, Upcoming (<= 7 days), or Future."""
        if self.is_completed:
            return "Completed"
        
        due_dt = self.parsed_due_datetime
        if not due_dt:
            return "Invalid Date"
        
        current = now or datetime.now()
        
        if due_dt < current:
            return "Overdue"
        elif due_dt.date() == current.date():
            return "Due Today"
        elif (due_dt - current).days <= 7:
            return "Upcoming"
        else:
            return "Future"

    def days_until_due(self, now: Optional[datetime] = None) -> float:
        """Calculates days remaining. Negative if overdue."""
        due_dt = self.parsed_due_datetime
        if not due_dt:
            return 0.0
        current = now or datetime.now()
        delta = due_dt - current
        return round(delta.total_seconds() / 86400.0, 2)
