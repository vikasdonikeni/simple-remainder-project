"""Multi-Format Summary and Audit Log Exporter."""

import csv
import os
from datetime import datetime
from typing import List, Dict, Any
from src.models import Reminder
from src.analytics import ExecutiveAnalytics


class Exporter:
    """Exports reminder data and summaries into Markdown, Plain-Text Log, and CSV."""

    def __init__(self, export_dir: str = "exports"):
        self.export_dir = export_dir
        os.makedirs(self.export_dir, exist_ok=True)

    def export_markdown(self, reminders: List[Reminder], filepath: str = "exports/summary_report.md") -> str:
        """Generates a rich structured Markdown report with executive summary tables."""
        summary = ExecutiveAnalytics.generate_summary(reminders)
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        lines = [
            "# 📋 Simple Reminder List - Executive Summary Report",
            f"*Generated on: {now_str}*",
            "",
            "## 1. Executive Performance Metrics",
            "",
            "| Metric | Value | Indicator |",
            "| :--- | :--- | :--- |",
            f"| **Total Records** | `{summary['total_records']}` | Total volume |",
            f"| **Active / Pending** | `{summary['pending_count']}` | Work in progress |",
            f"| **Completed** | `{summary['completed_count']}` | Successfully resolved |",
            f"| **Completion Rate** | `{summary['completion_rate_pct']}%` | Progress velocity |",
            f"| **Overdue Items** | `{summary['overdue_count']}` | ⚠️ Needs attention |",
            f"| **Overdue Rate** | `{summary['overdue_rate_pct']}%` | Deficit index |",
            f"| **Due Today** | `{summary['due_today_count']}` | 🔔 High urgency |",
            f"| **Upcoming (7 Days)** | `{summary['upcoming_7d_count']}` | Near-term horizon |",
            f"| **Average Lead Time** | `{summary['avg_lead_time_days']} days` | Task runway |",
            f"| **Critical Breaches** | `{summary['critical_alerts_count']}` | 🚨 Immediate action |",
            "",
            "## 2. Priority Distribution",
            "",
            "| Priority | Count | Percentage |",
            "| :--- | :--- | :--- |"
        ]

        total = summary["total_records"] or 1
        for p, count in summary["priority_breakdown"].items():
            pct = round((count / total) * 100, 1)
            lines.append(f"| **{p}** | {count} | {pct}% |")

        lines.extend([
            "",
            "## 3. Category Breakdown",
            "",
            "| Category | Count | Percentage |",
            "| :--- | :--- | :--- |"
        ])

        for cat, count in summary["category_breakdown"].items():
            pct = round((count / total) * 100, 1)
            lines.append(f"| {cat} | {count} | {pct}% |")

        lines.extend([
            "",
            "## 4. Current Reminders Registry",
            "",
            "| ID | Title | Category | Priority | Status | Due Date | Urgency |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |"
        ])

        now = datetime.now()
        for r in reminders:
            dyn_status = r.dynamic_status(now)
            days = r.days_until_due(now)
            urgency_str = f"{days}d" if not r.is_completed else "Done"
            lines.append(f"| `{r.id}` | {r.title} | {r.category} | {r.priority} | **{dyn_status}** | {r.due_date} | {urgency_str} |")

        lines.append("")
        content = "\n".join(lines)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return filepath

    def export_audit_log(self, reminders: List[Reminder], filepath: str = "exports/audit_log.txt") -> str:
        """Generates a plain-text chronological audit log of all records."""
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        lines = [
            "=" * 80,
            f"SIMPLE REMINDER LIST - SYSTEM AUDIT LOG",
            f"Timestamp: {now_str}",
            f"Total Tracked Records: {len(reminders)}",
            "=" * 80,
            ""
        ]

        for idx, r in enumerate(reminders, 1):
            lines.append(f"[{idx:03d}] ID: {r.id}")
            lines.append(f"      Title      : {r.title}")
            lines.append(f"      Category   : {r.category}")
            lines.append(f"      Priority   : {r.priority}")
            lines.append(f"      Status     : {r.status} (Dynamic: {r.dynamic_status()})")
            lines.append(f"      Due Date   : {r.due_date}")
            lines.append(f"      Created At : {r.created_at}")
            lines.append(f"      Resolved At: {r.completed_at or 'N/A'}")
            if r.description:
                lines.append(f"      Notes      : {r.description}")
            lines.append("-" * 60)

        content = "\n".join(lines)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return filepath

    def export_csv(self, reminders: List[Reminder], filepath: str = "exports/export_data.csv") -> str:
        """Exports standardized CSV for spreadsheet ingestion."""
        fieldnames = [
            "id", "title", "description", "category", "priority",
            "status", "dynamic_status", "due_date", "days_remaining",
            "created_at", "completed_at"
        ]
        now = datetime.now()
        with open(filepath, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in reminders:
                d = r.to_dict()
                d["dynamic_status"] = r.dynamic_status(now)
                d["days_remaining"] = r.days_until_due(now)
                writer.writerow(d)

        return filepath
