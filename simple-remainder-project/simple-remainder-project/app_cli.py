"""Interactive Terminal Interface for Simple Reminder List.
Project #109: Simple Reminder List | FutureReady Hack
"""

import os
import sys
import math
from datetime import datetime
from typing import List, Optional

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.models import Reminder, Priority, Status, ReminderCategory
from src.engine import ReminderEngine
from src.analytics import ExecutiveAnalytics
from src.exporter import Exporter
from src.importer import BulkImporter
from src.validation import (
    prompt_text,
    prompt_date,
    prompt_choice,
    prompt_int,
    sanitize_string,
    validate_title,
    validate_date_string
)

# --- ANSI Color Utilities ---
class Colors:
    HEADER = "\033[95m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    UNDERLINE = "\033[4m"
    RESET = "\033[0m"


def color_status(status_str: str) -> str:
    """Color codes dynamic status flags."""
    s = status_str.upper()
    if s == "OVERDUE":
        return f"{Colors.RED}{Colors.BOLD}OVERDUE{Colors.RESET}"
    elif s == "DUE TODAY":
        return f"{Colors.YELLOW}{Colors.BOLD}DUE TODAY{Colors.RESET}"
    elif s == "UPCOMING":
        return f"{Colors.GREEN}UPCOMING{Colors.RESET}"
    elif s == "COMPLETED":
        return f"{Colors.CYAN}COMPLETED{Colors.RESET}"
    elif s == "FUTURE":
        return f"{Colors.BLUE}FUTURE{Colors.RESET}"
    return status_str


def color_priority(prio: str) -> str:
    """Color codes priority strings."""
    p = prio.upper()
    if p == "URGENT":
        return f"{Colors.RED}{Colors.BOLD}URGENT{Colors.RESET}"
    elif p == "HIGH":
        return f"{Colors.YELLOW}{Colors.BOLD}HIGH{Colors.RESET}"
    elif p == "MEDIUM":
        return f"{Colors.BLUE}MEDIUM{Colors.RESET}"
    elif p == "LOW":
        return f"{Colors.DIM}LOW{Colors.RESET}"
    return prio


class ReminderCLI:
    """Menu-driven interactive console prompt facilitating guided workflow steps."""

    def __init__(self):
        self.engine = ReminderEngine()
        self.exporter = Exporter()
        self.page_size = 8

    def run(self):
        """Primary navigation dispatch loop."""
        self.print_welcome_banner()

        while True:
            self.display_threshold_alerts()
            self.print_main_menu()
            choice = input(f"{Colors.BOLD}Select an option (1-9): {Colors.RESET}").strip()

            if choice == "1":
                self.action_view_reminders()
            elif choice == "2":
                self.action_add_reminder()
            elif choice == "3":
                self.action_search_filter()
            elif choice == "4":
                self.action_toggle_status()
            elif choice == "5":
                self.action_edit_reminder()
            elif choice == "6":
                self.action_delete_reminder()
            elif choice == "7":
                self.action_executive_summary()
            elif choice == "8":
                self.action_export_import_menu()
            elif choice == "9" or choice.lower() in ("q", "quit", "exit"):
                print(f"\n{Colors.GREEN}State saved to local storage. Thank you for using Simple Reminder List!{Colors.RESET}\n")
                break
            else:
                print(f"\n{Colors.RED}[!] Invalid selection. Please enter a number between 1 and 9.{Colors.RESET}\n")

    def print_welcome_banner(self):
        banner = f"""
{Colors.CYAN}{Colors.BOLD}================================================================================
          F U T U R E   R E A D Y   H A C K  -  P R O J E C T   # 1 0 9
                  S I M P L E   R E M I N D E R   L I S T
================================================================================{Colors.RESET}
  {Colors.DIM}Domain: Digital Tools & Productivity | Zero-Dependency Python Core{Colors.RESET}
  {Colors.DIM}Storage: Dual Persistence [JSON: {self.engine.storage.json_path}] & [CSV: {self.engine.storage.csv_path}]{Colors.RESET}
"""
        print(banner)

    def display_threshold_alerts(self):
        """Displays prominent warning flags for overdue and critical tasks."""
        warnings = self.engine.get_threshold_warnings()
        if not warnings:
            return

        criticals = [w for w in warnings if w["level"] == "CRITICAL"]
        due_soons = [w for w in warnings if w["level"] == "URGENT_SOON"]

        if criticals or due_soons:
            print(f"{Colors.RED}{Colors.BOLD}┌─ ⚠️  ACTIVE THRESHOLD WARNINGS ({len(warnings)} total){Colors.RESET}")
            for c in criticals[:3]:
                print(f"{Colors.RED}│  🚨 [CRITICAL OVERDUE] {c['message']}{Colors.RESET}")
            for ds in due_soons[:2]:
                print(f"{Colors.YELLOW}│  🔔 [DUE IN <24H]      {ds['message']}{Colors.RESET}")
            if len(criticals) + len(due_soons) > 5:
                print(f"{Colors.DIM}│  ... and {len(warnings) - 5} more warnings{Colors.RESET}")
            print(f"{Colors.RED}└──────────────────────────────────────────────────────────{Colors.RESET}\n")

    def print_main_menu(self):
        total = len(self.engine.reminders)
        now = datetime.now()
        overdue = sum(1 for r in self.engine.reminders if r.dynamic_status(now) == "Overdue")
        today = sum(1 for r in self.engine.reminders if r.dynamic_status(now) == "Due Today")

        status_strip = f"{Colors.DIM}[Total: {total} | {Colors.RED}Overdue: {overdue}{Colors.RESET}{Colors.DIM} | {Colors.YELLOW}Today: {today}{Colors.RESET}{Colors.DIM}]{Colors.RESET}"

        print(f"{Colors.BOLD}Main Navigation {status_strip}:{Colors.RESET}")
        print("  [1] 📋 View All Reminders (Paginated Table)")
        print("  [2] ➕ Add New Reminder (Defensive Validation)")
        print("  [3] 🔍 Search & Multi-Criteria Filter")
        print("  [4] ✔️  Mark Reminder Complete / Pending")
        print("  [5] ✏️  Edit / Update Reminder")
        print("  [6] 🗑️  Delete Reminder")
        print("  [7] 📊 Executive Summary & Analytics")
        print("  [8] 💾 Data Export & Bulk CSV Import")
        print("  [9] 🚪 Exit Application\n")

    # --- Feature 1: Paginated Table Display ---

    def render_table(self, reminders: List[Reminder], page: int = 1, page_size: int = 8) -> Tuple_Pagination:
        now = datetime.now()
        total_items = len(reminders)
        total_pages = max(1, math.ceil(total_items / page_size))
        page = max(1, min(page, total_pages))

        start_idx = (page - 1) * page_size
        end_idx = min(start_idx + page_size, total_items)
        page_items = reminders[start_idx:end_idx]

        print("\n" + "=" * 90)
        print(f"{'ID':<8} {'TITLE':<28} {'CATEGORY':<12} {'PRIORITY':<10} {'DUE DATE':<18} {'STATUS':<12}")
        print("-" * 90)

        if not page_items:
            print("  (No reminders found matching query.)")
        else:
            for r in page_items:
                dyn_stat = r.dynamic_status(now)
                c_stat = color_status(dyn_stat)
                c_prio = color_priority(r.priority)
                t_trunc = (r.title[:25] + "...") if len(r.title) > 28 else r.title
                print(f"{r.id:<8} {t_trunc:<28} {r.category:<12} {c_prio:<19} {r.due_date:<18} {c_stat}")

        print("=" * 90)
        print(f"Showing page {page} of {total_pages} (Total: {total_items} reminders)")
        return page, total_pages

    def action_view_reminders(self, initial_list: Optional[List[Reminder]] = None, title_label: str = "All Reminders"):
        items = initial_list if initial_list is not None else self.engine.reminders
        current_page = 1

        while True:
            print(f"\n{Colors.BOLD}--- {title_label} ---{Colors.RESET}")
            current_page, total_pages = self.render_table(items, page=current_page, page_size=self.page_size)

            prompt = f"Options: [n] Next, [p] Prev, [v <ID>] View Details, [s] Sort, [b] Back to Menu: "
            cmd = input(prompt).strip().lower()

            if cmd == "n":
                if current_page < total_pages:
                    current_page += 1
                else:
                    print(f"{Colors.YELLOW}Already on the last page.{Colors.RESET}")
            elif cmd == "p":
                if current_page > 1:
                    current_page -= 1
                else:
                    print(f"{Colors.YELLOW}Already on the first page.{Colors.RESET}")
            elif cmd.startswith("v "):
                rem_id = cmd.split(" ", 1)[1].strip()
                self.show_reminder_details(rem_id)
            elif cmd == "s":
                items = self.prompt_sort_options(items)
                current_page = 1
            elif cmd in ("b", "q", ""):
                break
            else:
                # If user typed just an ID
                match = self.engine.get_reminder(cmd)
                if match:
                    self.show_reminder_details(cmd)
                else:
                    print(f"{Colors.RED}[!] Unrecognized command. Use [n], [p], [v <ID>], or [b].{Colors.RESET}")

    def show_reminder_details(self, reminder_id: str):
        reminder = self.engine.get_reminder(reminder_id)
        if not reminder:
            print(f"\n{Colors.RED}[!] Reminder with ID '{reminder_id}' not found.{Colors.RESET}\n")
            return

        now = datetime.now()
        dyn_stat = reminder.dynamic_status(now)
        days = reminder.days_until_due(now)

        print("\n" + "─" * 60)
        print(f"{Colors.BOLD}REMINDER DETAILS [ID: {reminder.id}]{Colors.RESET}")
        print("─" * 60)
        print(f"  Title       : {Colors.BOLD}{reminder.title}{Colors.RESET}")
        print(f"  Description : {reminder.description or '(None)'}")
        print(f"  Category    : {reminder.category}")
        print(f"  Priority    : {color_priority(reminder.priority)}")
        print(f"  Due Date    : {reminder.due_date} ({days} days remaining)")
        print(f"  Status      : {color_status(dyn_stat)} (Raw: {reminder.status})")
        print(f"  Created At  : {reminder.created_at}")
        print(f"  Completed At: {reminder.completed_at or 'N/A'}")
        print("─" * 60)
        input("Press Enter to continue...")

    def prompt_sort_options(self, items: List[Reminder]) -> List[Reminder]:
        print("\nSort by:")
        print("  [1] Due Date (Earliest first)")
        print("  [2] Due Date (Latest first)")
        print("  [3] Priority (Urgent first)")
        print("  [4] Title (A-Z)")
        print("  [5] Urgency (Overdue & High Priority first)")
        choice = input("Enter choice (1-5): ").strip()

        now = datetime.now()
        if choice == "1":
            return sorted(items, key=lambda x: x.parsed_due_datetime or datetime.max)
        elif choice == "2":
            return sorted(items, key=lambda x: x.parsed_due_datetime or datetime.min, reverse=True)
        elif choice == "3":
            order = {"urgent": 4, "high": 3, "medium": 2, "low": 1}
            return sorted(items, key=lambda x: order.get(x.priority.lower(), 0), reverse=True)
        elif choice == "4":
            return sorted(items, key=lambda x: x.title.lower())
        elif choice == "5":
            prio_order = {"urgent": 4, "high": 3, "medium": 2, "low": 1}
            return sorted(items, key=lambda x: (x.days_until_due(now), -prio_order.get(x.priority.lower(), 2)))
        return items

    # --- Feature 2: Add Reminder with Defensive Input Validation ---

    def action_add_reminder(self):
        print(f"\n{Colors.BOLD}--- ➕ Add New Reminder ---{Colors.RESET}")
        print(f"{Colors.DIM}(Input validation active. Blank inputs & malformed formats will be reprompted.){Colors.RESET}")

        # Title
        title = prompt_text("  Title: ", min_len=2, max_len=100)
        if not title:
            return

        # Description (optional)
        description = prompt_text("  Description (optional, Enter to skip): ", min_len=0, max_len=500, allow_blank=True)

        # Due Date
        print(f"  {Colors.DIM}Format: 'YYYY-MM-DD' or 'YYYY-MM-DD HH:MM' (e.g. 2026-12-01 10:00){Colors.RESET}")
        due_date = prompt_date("  Due Date: ", allow_past=False)
        if not due_date:
            return

        # Category
        categories = [c.value for c in ReminderCategory]
        category = prompt_choice("  Select Category:", categories, default_index=0)

        # Priority
        priorities = [p.value for p in Priority]
        priority = prompt_choice("  Select Priority:", priorities, default_index=1)

        ok, msg, created = self.engine.add_reminder(
            title=title,
            due_date=due_date,
            category=category,
            priority=priority,
            description=description,
            allow_past=False
        )

        if ok and created:
            print(f"\n{Colors.GREEN}✔ Successfully created reminder [{created.id}]: '{created.title}'{Colors.RESET}\n")
        else:
            print(f"\n{Colors.RED}[!] Failed to create reminder: {msg}{Colors.RESET}\n")

    # --- Feature 3: Query & Search ---

    def action_search_filter(self):
        print(f"\n{Colors.BOLD}--- 🔍 Query & Search Reminders ---{Colors.RESET}")
        kw = prompt_text("  Search keyword in title/notes (Enter to skip): ", allow_blank=True)

        print("\n  Filter by Status:")
        status_opts = ["All", "Pending", "Completed", "Overdue", "Due Today", "Upcoming"]
        stat_choice = prompt_choice("  Select Status Filter:", status_opts, default_index=0)

        print("\n  Filter by Category:")
        cat_opts = ["All"] + [c.value for c in ReminderCategory]
        cat_choice = prompt_choice("  Select Category Filter:", cat_opts, default_index=0)

        print("\n  Filter by Priority:")
        prio_opts = ["All"] + [p.value for p in Priority]
        prio_choice = prompt_choice("  Select Priority Filter:", prio_opts, default_index=0)

        results = self.engine.query_reminders(
            keyword=kw if kw else None,
            category=cat_choice,
            priority=prio_choice,
            status_filter=stat_choice
        )

        print(f"\n{Colors.GREEN}Found {len(results)} matching reminder(s).{Colors.RESET}")
        self.action_view_reminders(initial_list=results, title_label="Search Results")

    # --- Feature 4: Toggle Status ---

    def action_toggle_status(self):
        print(f"\n{Colors.BOLD}--- ✔️ Toggle Completion Status ---{Colors.RESET}")
        rem_id = prompt_text("  Enter Reminder ID: ")
        if not rem_id:
            return

        ok, msg, rem = self.engine.toggle_status(rem_id)
        if ok and rem:
            c_stat = color_status(rem.status)
            print(f"\n{Colors.GREEN}✔ Reminder '{rem.title}' marked as {c_stat}.{Colors.RESET}\n")
        else:
            print(f"\n{Colors.RED}[!] {msg}{Colors.RESET}\n")

    # --- Feature 5: Edit Reminder ---

    def action_edit_reminder(self):
        print(f"\n{Colors.BOLD}--- ✏️ Edit Reminder ---{Colors.RESET}")
        rem_id = prompt_text("  Enter Reminder ID to edit: ")
        if not rem_id:
            return

        r = self.engine.get_reminder(rem_id)
        if not r:
            print(f"\n{Colors.RED}[!] Reminder with ID '{rem_id}' not found.{Colors.RESET}\n")
            return

        print(f"\nEditing: {r.title} (Press Enter to keep current value)")

        # Title
        new_title = input(f"  Title [{r.title}]: ").strip()
        # Description
        new_desc = input(f"  Description [{r.description}]: ").strip()
        # Due Date
        new_date = input(f"  Due Date [{r.due_date}]: ").strip()
        # Category
        print(f"  Current Category: {r.category}")
        change_cat = input("  Change Category? (y/n) [n]: ").strip().lower()
        new_cat = None
        if change_cat == "y":
            new_cat = prompt_choice("Select Category:", [c.value for c in ReminderCategory])

        # Priority
        print(f"  Current Priority: {r.priority}")
        change_prio = input("  Change Priority? (y/n) [n]: ").strip().lower()
        new_prio = None
        if change_prio == "y":
            new_prio = prompt_choice("Select Priority:", [p.value for p in Priority])

        ok, msg, updated = self.engine.update_reminder(
            reminder_id=r.id,
            title=new_title if new_title else None,
            description=new_desc if new_desc else None,
            due_date=new_date if new_date else None,
            category=new_cat,
            priority=new_prio
        )

        if ok and updated:
            print(f"\n{Colors.GREEN}✔ Reminder '{updated.title}' updated successfully.{Colors.RESET}\n")
        else:
            print(f"\n{Colors.RED}[!] Update failed: {msg}{Colors.RESET}\n")

    # --- Feature 6: Delete Reminder ---

    def action_delete_reminder(self):
        print(f"\n{Colors.BOLD}--- 🗑️ Delete Reminder ---{Colors.RESET}")
        rem_id = prompt_text("  Enter Reminder ID to delete: ")
        if not rem_id:
            return

        r = self.engine.get_reminder(rem_id)
        if not r:
            print(f"\n{Colors.RED}[!] Reminder with ID '{rem_id}' not found.{Colors.RESET}\n")
            return

        confirm = input(f"  {Colors.YELLOW}Are you sure you want to delete '{r.title}'? (y/N): {Colors.RESET}").strip().lower()
        if confirm == "y":
            ok, msg, _ = self.engine.delete_reminder(rem_id)
            if ok:
                print(f"\n{Colors.GREEN}✔ {msg}{Colors.RESET}\n")
            else:
                print(f"\n{Colors.RED}[!] {msg}{Colors.RESET}\n")
        else:
            print("\n  Deletion cancelled.\n")

    # --- Feature 7: Executive Summary & Analytics ---

    def action_executive_summary(self):
        print(f"\n{Colors.BOLD}================================================================================")
        print("                  E X E C U T I V E   S U M M A R Y   R E P O R T")
        print(f"================================================================================{Colors.RESET}")

        summary = ExecutiveAnalytics.generate_summary(self.engine.reminders)

        print(f"\n{Colors.BOLD}1. High-Level Performance Metrics:{Colors.RESET}")
        print(f"  • Total Tracked Records    : {Colors.BOLD}{summary['total_records']}{Colors.RESET}")
        print(f"  • Active / Pending Tasks   : {summary['pending_count']}")
        print(f"  • Completed Tasks          : {Colors.CYAN}{summary['completed_count']}{Colors.RESET}")
        print(f"  • Completion Rate          : {Colors.GREEN}{summary['completion_rate_pct']}%{Colors.RESET}")
        print(f"  • Overdue Items            : {Colors.RED}{Colors.BOLD}{summary['overdue_count']}{Colors.RESET} ({summary['overdue_rate_pct']}% of pending)")
        print(f"  • Due Today                : {Colors.YELLOW}{summary['due_today_count']}{Colors.RESET}")
        print(f"  • Upcoming (Next 7 Days)   : {summary['upcoming_7d_count']}")
        print(f"  • Average Lead Runway      : {summary['avg_lead_time_days']} days")
        print(f"  • Critical Threshold Flags : {Colors.RED}{summary['critical_alerts_count']}{Colors.RESET}")

        print(f"\n{Colors.BOLD}2. Priority Breakdown:{Colors.RESET}")
        total = summary['total_records'] or 1
        for p, count in summary['priority_breakdown'].items():
            bar = "█" * int((count / total) * 30)
            pct = round((count / total) * 100, 1)
            c_p = color_priority(p)
            print(f"  {c_p:<18} [{bar:<30}] {count:>3} ({pct:>5}%)")

        print(f"\n{Colors.BOLD}3. Category Distribution:{Colors.RESET}")
        for cat, count in summary['category_breakdown'].items():
            bar = "▓" * int((count / total) * 30)
            pct = round((count / total) * 100, 1)
            print(f"  {cat:<12} [{bar:<30}] {count:>3} ({pct:>5}%)")

        print(f"\n{Colors.BOLD}4. Upcoming 7-Day Forecast Timeline:{Colors.RESET}")
        for day, count in summary['timeline_7d'].items():
            tick = "▪" * count
            print(f"  {day:<15}: {tick} ({count})")

        print("\n" + "=" * 80)
        input("Press Enter to return to main menu...")

    # --- Feature 8: Export & Bulk Import ---

    def action_export_import_menu(self):
        while True:
            print(f"\n{Colors.BOLD}--- 💾 Data Export & Bulk CSV Import ---{Colors.RESET}")
            print("  [1] 📄 Export Executive Summary to Markdown (.md)")
            print("  [2] 📜 Export Plain-Text Chronological Audit Log (.txt)")
            print("  [3] 📊 Export Normalized Data to CSV (.csv)")
            print("  [4] 📥 Ingest Bulk CSV Dataset (with row error log)")
            print("  [5] ↩️  Back to Main Menu")

            choice = input("\nSelect option (1-5): ").strip()

            if choice == "1":
                path = self.exporter.export_markdown(self.engine.reminders)
                print(f"\n{Colors.GREEN}✔ Markdown report generated: {path}{Colors.RESET}")
            elif choice == "2":
                path = self.exporter.export_audit_log(self.engine.reminders)
                print(f"\n{Colors.GREEN}✔ Plain-text audit log generated: {path}{Colors.RESET}")
            elif choice == "3":
                path = self.exporter.export_csv(self.engine.reminders)
                print(f"\n{Colors.GREEN}✔ Standardized CSV exported: {path}{Colors.RESET}")
            elif choice == "4":
                file_in = prompt_text("  Enter CSV file path to import: ")
                if file_in:
                    try:
                        valid, errors, summary = BulkImporter.import_csv(file_in)
                        for r in valid:
                            self.engine.reminders.append(r)
                        self.engine.save()
                        print(f"\n{Colors.GREEN}✔ {summary}{Colors.RESET}")
                        if errors:
                            print(f"{Colors.YELLOW}⚠️ {len(errors)} invalid rows logged to exports/import_errors.log{Colors.RESET}")
                    except Exception as ex:
                        print(f"\n{Colors.RED}[!] Bulk import failed: {ex}{Colors.RESET}")
            elif choice == "5":
                break


Tuple_Pagination = tuple[int, int]


if __name__ == "__main__":
    app = ReminderCLI()
    app.run()
