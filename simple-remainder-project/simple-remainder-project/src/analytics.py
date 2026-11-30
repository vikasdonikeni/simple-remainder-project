"""Executive Summary and Analytics Aggregation Module."""

from datetime import datetime, timedelta
from typing import List, Dict, Any
from collections import Counter
from src.models import Reminder, Status, Priority


class ExecutiveAnalytics:
    """Computes totals, averages, status indicators, and trends across reminders."""

    @staticmethod
    def generate_summary(reminders: List[Reminder]) -> Dict[str, Any]:
        """Calculates comprehensive executive summary metrics."""
        now = datetime.now()
        total_count = len(reminders)
        
        if total_count == 0:
            return {
                "total_records": 0,
                "completed_count": 0,
                "pending_count": 0,
                "overdue_count": 0,
                "due_today_count": 0,
                "upcoming_7d_count": 0,
                "future_count": 0,
                "completion_rate_pct": 0.0,
                "overdue_rate_pct": 0.0,
                "priority_breakdown": {p.value: 0 for p in Priority},
                "category_breakdown": {},
                "avg_lead_time_days": 0.0,
                "critical_alerts_count": 0,
                "timeline_7d": {}
            }

        completed_count = sum(1 for r in reminders if r.is_completed)
        pending_count = total_count - completed_count

        # Dynamic status distribution
        dynamic_counts = Counter(r.dynamic_status(now) for r in reminders)
        overdue_count = dynamic_counts.get("Overdue", 0)
        due_today_count = dynamic_counts.get("Due Today", 0)
        upcoming_7d_count = dynamic_counts.get("Upcoming", 0)
        future_count = dynamic_counts.get("Future", 0)

        # Priority breakdown
        priority_breakdown = {p.value: 0 for p in Priority}
        for r in reminders:
            priority_breakdown[r.priority] = priority_breakdown.get(r.priority, 0) + 1

        # Category breakdown
        category_breakdown = dict(Counter(r.category for r in reminders))

        # Rates
        completion_rate = round((completed_count / total_count) * 100.0, 1)
        overdue_rate = round((overdue_count / pending_count * 100.0), 1) if pending_count > 0 else 0.0

        # Average lead time (days remaining for all active pending tasks)
        lead_times = [
            r.days_until_due(now)
            for r in reminders
            if not r.is_completed and r.days_until_due(now) > 0
        ]
        avg_lead_time = round(sum(lead_times) / len(lead_times), 1) if lead_times else 0.0

        # Critical Alerts (Urgent/High overdue + due in < 24h)
        critical_alerts = 0
        for r in reminders:
            if not r.is_completed:
                dt = r.parsed_due_datetime
                if dt:
                    if dt < now and r.priority in (Priority.URGENT.value, Priority.HIGH.value):
                        critical_alerts += 1
                    elif 0 <= (dt - now).total_seconds() <= 86400:
                        critical_alerts += 1

        # 7-day upcoming forecast timeline
        timeline_7d = {}
        for d in range(7):
            target_day = (now + timedelta(days=d)).date()
            day_label = target_day.strftime("%a %b %d")
            timeline_7d[day_label] = 0

        for r in reminders:
            if not r.is_completed:
                dt = r.parsed_due_datetime
                if dt:
                    day_label = dt.date().strftime("%a %b %d")
                    if day_label in timeline_7d:
                        timeline_7d[day_label] += 1

        return {
            "total_records": total_count,
            "completed_count": completed_count,
            "pending_count": pending_count,
            "overdue_count": overdue_count,
            "due_today_count": due_today_count,
            "upcoming_7d_count": upcoming_7d_count,
            "future_count": future_count,
            "completion_rate_pct": completion_rate,
            "overdue_rate_pct": overdue_rate,
            "priority_breakdown": priority_breakdown,
            "category_breakdown": category_breakdown,
            "avg_lead_time_days": avg_lead_time,
            "critical_alerts_count": critical_alerts,
            "timeline_7d": timeline_7d
        }
