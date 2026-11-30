"""Generates realistic sample dataset (40+ entries) formatted in CSV and JSON."""

import csv
import json
import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.models import Reminder, ReminderCategory, Priority, Status

def generate_samples(base_date: datetime = None):
    now = base_date or datetime.now()

    def d_offset(days: float, hour: int = 17, minute: int = 0) -> str:
        target = now + timedelta(days=days)
        target = target.replace(hour=hour, minute=minute, second=0)
        return target.strftime("%Y-%m-%d %H:%M")

    raw_samples = [
        # --- Academic (Normal, Overdue, Upcoming) ---
        {
            "id": "ACAD-01",
            "title": "Submit Machine Learning Final Project",
            "description": "Upload Jupyter notebook and 10-page final report to Canvas portal.",
            "due_date": d_offset(2, 23, 59),
            "category": ReminderCategory.ACADEMIC.value,
            "priority": Priority.URGENT.value,
            "status": Status.PENDING.value
        },
        {
            "id": "ACAD-02",
            "title": "Read Operating Systems Chapter 7",
            "description": "Virtual memory paging algorithms and thrashing mitigation.",
            "due_date": d_offset(4, 18, 0),
            "category": ReminderCategory.ACADEMIC.value,
            "priority": Priority.MEDIUM.value,
            "status": Status.PENDING.value
        },
        {
            "id": "ACAD-03",
            "title": "CS201 Lab Report 3 Submission",
            "description": "Data structures benchmark writeup on AVL tree rotations.",
            "due_date": d_offset(-2, 23, 59),  # Overdue
            "category": ReminderCategory.ACADEMIC.value,
            "priority": Priority.HIGH.value,
            "status": Status.PENDING.value
        },
        {
            "id": "ACAD-04",
            "title": "Register for Spring Semester Courses",
            "description": "Consult academic advisor and confirm credit load clearance.",
            "due_date": d_offset(10, 12, 0),
            "category": ReminderCategory.ACADEMIC.value,
            "priority": Priority.HIGH.value,
            "status": Status.PENDING.value
        },
        {
            "id": "ACAD-05",
            "title": "Peer Review Research Paper Draft",
            "description": "Submit annotated feedback on distributed systems consensus protocol.",
            "due_date": d_offset(0, 20, 0),  # Due today
            "category": ReminderCategory.ACADEMIC.value,
            "priority": Priority.URGENT.value,
            "status": Status.PENDING.value
        },
        {
            "id": "ACAD-06",
            "title": "Physics Lab Midterm Exam",
            "description": "Covers thermodynamics and wave optics. Review formulas.",
            "due_date": d_offset(-5, 14, 0),
            "category": ReminderCategory.ACADEMIC.value,
            "priority": Priority.HIGH.value,
            "status": Status.COMPLETED.value,
            "completed_at": (now - timedelta(days=5)).strftime("%Y-%m-%d %H:%M:%S")
        },

        # --- Work & Engineering (Normal, Edge, Today) ---
        {
            "id": "WORK-01",
            "title": "Sprint Planning Meeting",
            "description": "Review backlog stories and estimate points for Sprint 24.",
            "due_date": d_offset(1, 10, 0),
            "category": ReminderCategory.WORK.value,
            "priority": Priority.HIGH.value,
            "status": Status.PENDING.value
        },
        {
            "id": "WORK-02",
            "title": "Deploy API Hotfix to Production",
            "description": "Patch CVE token expiration race condition in auth service.",
            "due_date": d_offset(0, 16, 30),  # Due today
            "category": ReminderCategory.WORK.value,
            "priority": Priority.URGENT.value,
            "status": Status.PENDING.value
        },
        {
            "id": "WORK-03",
            "title": "Client Status Presentation",
            "description": "Deliver Q4 performance summary deck to enterprise stakeholders.",
            "due_date": d_offset(5, 15, 0),
            "category": ReminderCategory.WORK.value,
            "priority": Priority.HIGH.value,
            "status": Status.PENDING.value
        },
        {
            "id": "WORK-04",
            "title": "Architecture Decision Record (ADR) Review",
            "description": "Document event-driven migration architecture using Kafka.",
            "due_date": d_offset(-1, 18, 0),  # Overdue
            "category": ReminderCategory.WORK.value,
            "priority": Priority.MEDIUM.value,
            "status": Status.PENDING.value
        },
        {
            "id": "WORK-05",
            "title": "Submit Weekly Timesheet",
            "description": "Log billable hours across engineering and client sprint boards.",
            "due_date": d_offset(3, 17, 0),
            "category": ReminderCategory.WORK.value,
            "priority": Priority.LOW.value,
            "status": Status.PENDING.value
        },
        {
            "id": "WORK-06",
            "title": "Renew AWS Cloud Certification",
            "description": "Solutions Architect Associate recertification exam voucher.",
            "due_date": d_offset(25, 11, 0),
            "category": ReminderCategory.WORK.value,
            "priority": Priority.MEDIUM.value,
            "status": Status.PENDING.value
        },
        {
            "id": "WORK-07",
            "title": "Code Review: PR #412 Payment Gateway",
            "description": "Verify idempotency keys and error retry handling logic.",
            "due_date": d_offset(-3, 12, 0),
            "category": ReminderCategory.WORK.value,
            "priority": Priority.HIGH.value,
            "status": Status.COMPLETED.value,
            "completed_at": (now - timedelta(days=3)).strftime("%Y-%m-%d %H:%M:%S")
        },

        # --- Finance (Bills, Rent, Taxes) ---
        {
            "id": "FIN-01",
            "title": "Pay Monthly Apartment Rent",
            "description": "Wire transfer payment to property management leasing portal.",
            "due_date": d_offset(1, 9, 0),
            "category": ReminderCategory.FINANCE.value,
            "priority": Priority.URGENT.value,
            "status": Status.PENDING.value
        },
        {
            "id": "FIN-02",
            "title": "Pay Electricity & Utility Bill",
            "description": "Verify monthly meter reading and pay via auto-debit portal.",
            "due_date": d_offset(-4, 23, 59),  # Overdue
            "category": ReminderCategory.FINANCE.value,
            "priority": Priority.HIGH.value,
            "status": Status.PENDING.value
        },
        {
            "id": "FIN-03",
            "title": "Submit Medical Insurance Claim",
            "description": "Upload hospital discharge receipts and prescription invoices.",
            "due_date": d_offset(6, 17, 0),
            "category": ReminderCategory.FINANCE.value,
            "priority": Priority.MEDIUM.value,
            "status": Status.PENDING.value
        },
        {
            "id": "FIN-04",
            "title": "Quarterly Estimated Tax Filing",
            "description": "Calculate freelance income deductions and file Form 1040-ES.",
            "due_date": d_offset(15, 23, 59),
            "category": ReminderCategory.FINANCE.value,
            "priority": Priority.HIGH.value,
            "status": Status.PENDING.value
        },
        {
            "id": "FIN-05",
            "title": "Renew Vehicle Auto Insurance",
            "description": "Compare comprehensive quote options and renew policy coverage.",
            "due_date": d_offset(30, 23, 59),
            "category": ReminderCategory.FINANCE.value,
            "priority": Priority.MEDIUM.value,
            "status": Status.PENDING.value
        },
        {
            "id": "FIN-06",
            "title": "Credit Card Payment Settlement",
            "description": "Clear outstanding statement balance before interest cutoff.",
            "due_date": d_offset(-6, 20, 0),
            "category": ReminderCategory.FINANCE.value,
            "priority": Priority.URGENT.value,
            "status": Status.COMPLETED.value,
            "completed_at": (now - timedelta(days=6)).strftime("%Y-%m-%d %H:%M:%S")
        },

        # --- Health & Wellness ---
        {
            "id": "HLTH-01",
            "title": "Annual Dental Cleaning & Checkup",
            "description": "Appointment at Metro Dental Center with Dr. Vance.",
            "due_date": d_offset(3, 11, 30),
            "category": ReminderCategory.HEALTH.value,
            "priority": Priority.HIGH.value,
            "status": Status.PENDING.value
        },
        {
            "id": "HLTH-02",
            "title": "Refill Allergy Prescription Medication",
            "description": "Order 90-day supply of antihistamine from pharmacy app.",
            "due_date": d_offset(0, 18, 0),  # Due today
            "category": ReminderCategory.HEALTH.value,
            "priority": Priority.URGENT.value,
            "status": Status.PENDING.value
        },
        {
            "id": "HLTH-03",
            "title": "Schedule Eye Exam & New Lens Prescription",
            "description": "Annual vision checkup for contact lenses and computer glasses.",
            "due_date": d_offset(14, 15, 0),
            "category": ReminderCategory.HEALTH.value,
            "priority": Priority.LOW.value,
            "status": Status.PENDING.value
        },
        {
            "id": "HLTH-04",
            "title": "Cardio Fitness Assessment Test",
            "description": "Resting heart rate check and VO2 max milestone recording.",
            "due_date": d_offset(-3, 8, 0),  # Overdue
            "category": ReminderCategory.HEALTH.value,
            "priority": Priority.LOW.value,
            "status": Status.PENDING.value
        },
        {
            "id": "HLTH-05",
            "title": "Flu Vaccination Clinic Visit",
            "description": "Walk-in flu shot at university campus health center.",
            "due_date": d_offset(-7, 10, 0),
            "category": ReminderCategory.HEALTH.value,
            "priority": Priority.MEDIUM.value,
            "status": Status.COMPLETED.value,
            "completed_at": (now - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
        },

        # --- Personal & Household ---
        {
            "id": "PERS-01",
            "title": "Renew Passport Book Before Expiration",
            "description": "Submit DS-82 renewal form with new passport photos and fee.",
            "due_date": d_offset(45, 16, 0),
            "category": ReminderCategory.PERSONAL.value,
            "priority": Priority.HIGH.value,
            "status": Status.PENDING.value
        },
        {
            "id": "PERS-02",
            "title": "Car Oil Change & Tire Rotation",
            "description": "Maintenance service at 45,000 miles milestone.",
            "due_date": d_offset(2, 9, 30),
            "category": ReminderCategory.PERSONAL.value,
            "priority": Priority.MEDIUM.value,
            "status": Status.PENDING.value
        },
        {
            "id": "PERS-03",
            "title": "Pick Up Dry Cleaning Suit",
            "description": "Ticket #8491 at Downtown Cleaners for wedding attire.",
            "due_date": d_offset(0, 19, 0),  # Due today
            "category": ReminderCategory.PERSONAL.value,
            "priority": Priority.MEDIUM.value,
            "status": Status.PENDING.value
        },
        {
            "id": "PERS-04",
            "title": "Buy Birthday Gift for Sarah",
            "description": "Order noise-cancelling headphones and greeting card.",
            "due_date": d_offset(7, 14, 0),
            "category": ReminderCategory.PERSONAL.value,
            "priority": Priority.HIGH.value,
            "status": Status.PENDING.value
        },
        {
            "id": "PERS-05",
            "title": "HVAC Air Filter Replacement",
            "description": "Replace MERV 11 furnace filters for winter heating cycle.",
            "due_date": d_offset(-8, 12, 0),  # Overdue
            "category": ReminderCategory.PERSONAL.value,
            "priority": Priority.LOW.value,
            "status": Status.PENDING.value
        },
        {
            "id": "PERS-06",
            "title": "Deep Clean Refrigerator & Pantry",
            "description": "Discard expired condiments and organize freezer storage bins.",
            "due_date": d_offset(-1, 16, 0),  # Overdue
            "category": ReminderCategory.PERSONAL.value,
            "priority": Priority.LOW.value,
            "status": Status.PENDING.value
        },
        {
            "id": "PERS-07",
            "title": "Return Library Books",
            "description": "Return 'Designing Data-Intensive Applications' to library drop-box.",
            "due_date": d_offset(-10, 18, 0),
            "category": ReminderCategory.PERSONAL.value,
            "priority": Priority.LOW.value,
            "status": Status.COMPLETED.value,
            "completed_at": (now - timedelta(days=10)).strftime("%Y-%m-%d %H:%M:%S")
        },

        # --- Other & Edge Cases ---
        {
            "id": "OTHR-01",
            "title": "Backup Personal Laptop to External SSD",
            "description": "Complete encrypted Time Machine / File History snapshot.",
            "due_date": d_offset(4, 21, 0),
            "category": ReminderCategory.OTHER.value,
            "priority": Priority.MEDIUM.value,
            "status": Status.PENDING.value
        },
        {
            "id": "OTHR-02",
            "title": "Cancel Streaming Subscription Free Trial",
            "description": "Avoid auto-renewal charge on premium streaming plan.",
            "due_date": d_offset(1, 12, 0),
            "category": ReminderCategory.OTHER.value,
            "priority": Priority.URGENT.value,
            "status": Status.PENDING.value
        },
        {
            "id": "OTHR-03",
            "title": "Clean Out Storage Locker Unit 4B",
            "description": "Sort donation boxes and move camping gear to garage.",
            "due_date": d_offset(18, 10, 0),
            "category": ReminderCategory.OTHER.value,
            "priority": Priority.LOW.value,
            "status": Status.PENDING.value
        },
        {
            "id": "OTHR-04",
            "title": "Renew Domain Name registration for portfolio",
            "description": "Renew .dev domain on registrar DNS management console.",
            "due_date": d_offset(12, 23, 59),
            "category": ReminderCategory.OTHER.value,
            "priority": Priority.HIGH.value,
            "status": Status.PENDING.value
        },
        {
            "id": "OTHR-05",
            "title": "Update Home Wi-Fi Router Firmware",
            "description": "Security update patch for WPA3 mesh access points.",
            "due_date": d_offset(-5, 22, 0),
            "category": ReminderCategory.OTHER.value,
            "priority": Priority.MEDIUM.value,
            "status": Status.COMPLETED.value,
            "completed_at": (now - timedelta(days=5)).strftime("%Y-%m-%d %H:%M:%S")
        },
        {
            "id": "OTHR-06",
            "title": "Donate Winter Coats to Charity Drive",
            "description": "Drop off sorted jackets at community center donation bin.",
            "due_date": d_offset(-12, 16, 0),
            "category": ReminderCategory.OTHER.value,
            "priority": Priority.LOW.value,
            "status": Status.COMPLETED.value,
            "completed_at": (now - timedelta(days=12)).strftime("%Y-%m-%d %H:%M:%S")
        }
    ]

    reminders = [Reminder.from_dict(item) for item in raw_samples]
    return reminders

def write_sample_files():
    reminders = generate_samples()

    # 1. Write data/sample_dataset.csv
    csv_path = "data/sample_dataset.csv"
    fieldnames = ["id", "title", "description", "due_date", "category", "priority", "status", "created_at", "completed_at"]
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in reminders:
            writer.writerow(r.to_dict())

    # 2. Write active data/reminders.json & data/reminders.csv
    json_path = "data/reminders.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump([r.to_dict() for r in reminders], f, indent=2, ensure_ascii=False)

    active_csv_path = "data/reminders.csv"
    with open(active_csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in reminders:
            writer.writerow(r.to_dict())

    print(f"Successfully generated {len(reminders)} sample records:")
    print(f"  • {csv_path}")
    print(f"  • {json_path}")
    print(f"  • {active_csv_path}")

if __name__ == "__main__":
    write_sample_files()
