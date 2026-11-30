# ⏰ Simple Reminder List (FutureReady Hack - Project #109)

> **Domain:** Digital Tools & Productivity | **Hackathon Mentor Guide Project #109**  
> A robust, beginner-friendly Python application that enables users to store reminders with dates, display upcoming/overdue items, enforce strict defensive input validation, guarantee local persistence (JSON/CSV), and deliver rich executive summary reporting.

---

## 🌟 Key Highlights & Feature Matrix

| Feature | Category | Description | Status |
| :--- | :--- | :--- | :---: |
| **Interactive Terminal Interface** | Core (Must-Have) | Menu-driven CLI with ANSI formatting, paginated tables, and guided workflow. | ✅ Implemented |
| **Defensive Input Validation** | Core (Must-Have) | Real-time sanitization, regex checks, boundary constraints, and loop wrappers. | ✅ Implemented |
| **Core Business Logic Engine** | Core (Must-Have) | CRUD operations, urgency scoring, dynamic status (Overdue, Due Today, Upcoming). | ✅ Implemented |
| **Local Data Persistence** | Core (Must-Have) | Dual-persistence (JSON & CSV) with self-healing recovery from missing/corrupt files. | ✅ Implemented |
| **Record Query & Search** | Core (Must-Have) | Keyword search, category filtering, priority filtering, and date range query. | ✅ Implemented |
| **Executive Summary Module** | Core (Must-Have) | Aggregation computing totals, overdue rates, lead times, and category breakdown. | ✅ Implemented |
| **Multi-Format Summary Export** | Stretch (Good-to-Have) | Structured Markdown (`.md`), plain-text audit logs (`.txt`), and CSV spreadsheets. | ✅ Implemented |
| **Threshold Warning Flags** | Stretch (Good-to-Have) | Automated visual warning indicators for overdue high/urgent items and <24h deadlines. | ✅ Implemented |
| **Modern GUI (Streamlit)** | Stretch (Good-to-Have) | Reactive web UI with KPI metric cards, filters, interactive charts, and forms. | ✅ Implemented |
| **Bulk Dataset Ingestion** | Stretch (Good-to-Have) | Legacy CSV import tool with automatic format validation and detailed row error log. | ✅ Implemented |

---

## 📂 Project Architecture

```
simple-reminder-project/
├── data/
│   ├── reminders.json             # Active JSON storage (primary)
│   ├── reminders.csv              # Active CSV storage (sync)
│   └── sample_dataset.csv         # 37+ pre-seeded realistic test records
├── exports/                       # Target directory for generated reports
│   ├── summary_report.md          # Structured Markdown report with tables
│   ├── audit_log.txt              # Plain-text chronological audit log
│   ├── export_data.csv            # Standardized CSV spreadsheet
│   └── import_errors.log          # Detailed error log for bulk CSV ingestion
├── src/
│   ├── __init__.py
│   ├── models.py                  # Reminder dataclass, Priority & Status Enums
│   ├── validation.py              # Defensive input sanitization & prompt loopers
│   ├── storage.py                 # Self-healing JSON & CSV persistence
│   ├── engine.py                  # Business logic, query engine & urgency calculations
│   ├── analytics.py               # Executive summary metrics & trend computations
│   ├── exporter.py                # Multi-format report generators (Markdown, TXT, CSV)
│   └── importer.py                # Bulk CSV importer with row-by-row validation logger
├── tests/
│   ├── __init__.py
│   └── test_engine.py             # 12 automated unit tests (100% pass rate)
├── app_cli.py                     # Interactive Terminal CLI Application
├── app_gui.py                     # Modern Streamlit Web GUI Application
├── requirements.txt               # Dependencies
└── README.md                      # Complete documentation & demo guide
```

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10+ (Tested on Python 3.14)
- (Optional for GUI) `pip install -r requirements.txt`

### 2. Running the Interactive Terminal CLI (Core)
The Terminal Interface uses Python's standard library with zero third-party dependencies:
```bash
python app_cli.py
```

### 3. Running the Modern Streamlit GUI (Modern GUI Option)
Launch the modern, responsive web application:
```bash
streamlit run app_gui.py
```
*The app will automatically open in your default browser at `http://localhost:8501`.*

### 4. Running the Automated Unit Test Suite
Run the 12 comprehensive unit tests:
```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

---

## 🖥️ User Interfaces

### Option A: Interactive Terminal Interface (`app_cli.py`)
Features:
- **Branded Welcome Header**: Project title, storage path indicators, domain context.
- **Threshold Alerts Banner**: Prominently highlights critical overdue tasks and tasks due in `< 24 hours`.
- **Paginated Table Viewer**: Fixed-width columns, color-coded dynamic statuses (`OVERDUE`, `DUE TODAY`, `UPCOMING`, `COMPLETED`), with `[n]` Next, `[p]` Previous, and `[v <ID>]` Detailed Inspection.
- **Defensive Input Wrappers**: Prevents program crashes from malformed, blank, or non-numeric inputs.
- **Executive Summary Dashboard**: ASCII progress bars for category and priority distributions, 7-day upcoming forecast timeline, and key performance rates.

### Option B: Modern Streamlit Web GUI (`app_gui.py`)
Features:
- **Real-Time KPI Cards**: Total records, active pending, overdue count with deficit percentage, due today count, and completion rate %.
- **Threshold Notification Drawer**: Expandable banner detailing urgent upcoming deadlines.
- **Search & Filter Drawer**: Instant keyword search, category dropdown, priority filter, dynamic status filter, and multi-criteria sorting.
- **One-Click Actions**: Complete/Reopen toggles, deletion, and real-time form validation.
- **Visual Analytics**: Interactive bar charts for category distribution and priority loads, plus a 7-day horizon timeline chart.
- **Export & Import Suite**: One-click download buttons for Markdown, Audit Log, and CSV, alongside drag-and-drop CSV file ingestion.

---

## 🛡️ Defensive Engineering & Self-Healing Storage

### 1. Crash-Proof Input Wrappers (`src/validation.py`)
Terminal and GUI inputs are strictly protected:
- Empty/blank inputs trigger explanatory guidance and reprompt loops.
- Dates must match `YYYY-MM-DD` or `YYYY-MM-DD HH:MM` and fall within 2000–2100.
- Newly created reminders reject dates in the past.
- Text inputs strip unprintable control characters and enforce length boundaries.

### 2. Self-Healing Storage (`src/storage.py`)
- Missing JSON or CSV files are automatically created with default templates on startup.
- Corrupted or unparseable JSON files (`JSONDecodeError`) are automatically detected: the corrupted file is safely backed up to `.corrupt.bak` and a fresh, clean database is initialized without crashing.

---

## 🎬 What a Good Demo Looks Like (Hackathon Walkthrough)

Follow this 5-step script during presentation:

1. **Launch the Terminal Interface**:
   ```bash
   python app_cli.py
   ```
   Showcase the branded banner, threshold warning badges for overdue tasks, and the live status counts.

2. **Demonstrate Paginated Browsing & Sorting**:
   - Choose `[1] View All Reminders`.
   - Press `[n]` to paginate, and `[s]` to sort by Urgency or Priority.
   - Type `v ACAD-01` to view full record metadata.

3. **Demonstrate Defensive Validation**:
   - Choose `[2] Add New Reminder`.
   - Intentionally press Enter without typing a title -> Notice the error prompt.
   - Enter an invalid date like `tomorrow` or a past date -> Notice the validation warning.
   - Enter valid details -> Record is saved instantly.

4. **Showcase Executive Summary & Exports**:
   - Choose `[7] Executive Summary & Analytics` -> Review completion rates and ASCII distribution bars.
   - Choose `[8] Data Export` -> Select option `[1]` to generate `exports/summary_report.md`.

5. **Verify Persistence & Launch Modern GUI**:
   - Exit the CLI with `[9]`.
   - Launch the Streamlit GUI:
     ```bash
     streamlit run app_gui.py
     ```
   - Show how all data is immediately intact, explore the interactive charts, and test the bulk CSV upload feature!
