"""Modern Streamlit GUI for Simple Reminder List.
Project #109: Simple Reminder List | FutureReady Hack
Run with: streamlit run app_gui.py
"""

import os
import sys
from datetime import datetime, date, time
import pandas as pd
import streamlit as st

# Add workspace directory to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.models import Reminder, Priority, Status, ReminderCategory
from src.engine import ReminderEngine
from src.analytics import ExecutiveAnalytics
from src.exporter import Exporter
from src.importer import BulkImporter
from src.validation import validate_title, validate_description, validate_date_string

# Page Configuration
st.set_page_config(
    page_title="Simple Reminder List",
    page_icon="⏰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Modern Streamlined Aesthetics
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E293B;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 0.95rem;
        color: #64748B;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 16px;
        text-align: center;
    }
    .status-overdue {
        background-color: #FEE2E2;
        color: #991B1B;
        padding: 3px 8px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .status-today {
        background-color: #FEF3C7;
        color: #92400E;
        padding: 3px 8px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .status-upcoming {
        background-color: #DCFCE7;
        color: #166534;
        padding: 3px 8px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .status-completed {
        background-color: #E0E7FF;
        color: #3730A3;
        padding: 3px 8px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .badge-urgent {
        background-color: #EF4444;
        color: white;
        padding: 2px 7px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 0.8rem;
    }
    .badge-high {
        background-color: #F59E0B;
        color: white;
        padding: 2px 7px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 0.8rem;
    }
    .badge-medium {
        background-color: #3B82F6;
        color: white;
        padding: 2px 7px;
        border-radius: 4px;
        font-size: 0.8rem;
    }
    .badge-low {
        background-color: #94A3B8;
        color: white;
        padding: 2px 7px;
        border-radius: 4px;
        font-size: 0.8rem;
    }
</style>
""", unsafe_allow_html=True)


# Initialize Session State
if "engine" not in st.session_state:
    st.session_state.engine = ReminderEngine()
if "exporter" not in st.session_state:
    st.session_state.exporter = Exporter()

engine: ReminderEngine = st.session_state.engine
exporter: Exporter = st.session_state.exporter


# --- Sidebar Navigation & Filtering ---
st.sidebar.image("https://api.iconify.design/lucide:alarm-clock.svg?color=%232563eb", width=48)
st.sidebar.title("Simple Reminder List")
st.sidebar.caption("FutureReady Hack • Project #109")

menu_choice = st.sidebar.radio(
    "Navigation",
    ["📋 All Reminders", "➕ Add Reminder", "📊 Executive Summary", "💾 Import / Export"],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.subheader("Quick Filters")

search_kw = st.sidebar.text_input("🔍 Search keyword", placeholder="Title or notes...")

filter_category = st.sidebar.selectbox(
    "Category",
    ["All"] + [c.value for c in ReminderCategory]
)

filter_priority = st.sidebar.selectbox(
    "Priority",
    ["All"] + [p.value for p in Priority]
)

filter_status = st.sidebar.selectbox(
    "Status",
    ["All", "Pending", "Completed", "Overdue", "Due Today", "Upcoming"]
)

sort_by_choice = st.sidebar.selectbox(
    "Sort By",
    ["Due Date (Earliest)", "Due Date (Latest)", "Urgency", "Priority", "Title"]
)

st.sidebar.markdown("---")
if st.sidebar.button("🔄 Reload from Disk"):
    engine.reload()
    st.sidebar.success("Reloaded fresh data from local persistence.")
    st.rerun()


# --- Top Level Header & Critical Alerts ---
st.markdown('<div class="main-header">⏰ Simple Reminder List</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Zero-friction task and deadline tracking with defensive validation & persistent storage</div>', unsafe_allow_html=True)

# Threshold Warning Banners
warnings = engine.get_threshold_warnings()
critical_alerts = [w for w in warnings if w["level"] == "CRITICAL"]
soon_alerts = [w for w in warnings if w["level"] == "URGENT_SOON"]

if critical_alerts or soon_alerts:
    with st.expander(f"⚠️ Active Threshold Warnings ({len(warnings)} Total)", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            if critical_alerts:
                st.error(f"🚨 **{len(critical_alerts)} Critical Overdue Reminders:**")
                for ca in critical_alerts[:3]:
                    st.write(f"- **{ca['reminder'].title}** [{ca['reminder'].priority}] • Due: {ca['reminder'].due_date}")
        with col2:
            if soon_alerts:
                st.warning(f"🔔 **{len(soon_alerts)} Imminent Reminders (Due in <24h):**")
                for sa in soon_alerts[:3]:
                    st.write(f"- **{sa['reminder'].title}** [{sa['reminder'].priority}] • Due: {sa['reminder'].due_date}")

# Key Metrics Row
summary = ExecutiveAnalytics.generate_summary(engine.reminders)
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Total Tracked", summary["total_records"])
m2.metric("Active Pending", summary["pending_count"])
m3.metric("Overdue", summary["overdue_count"], delta=f"{summary['overdue_rate_pct']}% of active", delta_color="inverse")
m4.metric("Due Today", summary["due_today_count"], delta="Immediate")
m5.metric("Completion Rate", f"{summary['completion_rate_pct']}%", delta=f"{summary['completed_count']} done")

st.markdown("---")


# ==========================================
# VIEW 1: ALL REMINDERS (Interactive Registry)
# ==========================================
if menu_choice == "📋 All Reminders":
    st.subheader("📋 Reminder Registry")

    # Map sort choices
    sort_key = "due_date"
    sort_asc = True
    if sort_by_choice == "Due Date (Earliest)":
        sort_key, sort_asc = "due_date", True
    elif sort_by_choice == "Due Date (Latest)":
        sort_key, sort_asc = "due_date", False
    elif sort_by_choice == "Urgency":
        sort_key, sort_asc = "urgency", True
    elif sort_by_choice == "Priority":
        sort_key, sort_asc = "priority", False
    elif sort_by_choice == "Title":
        sort_key, sort_asc = "title", True

    filtered_list = engine.query_reminders(
        keyword=search_kw if search_kw else None,
        category=filter_category,
        priority=filter_priority,
        status_filter=filter_status,
        sort_by=sort_key,
        sort_asc=sort_asc
    )

    st.write(f"Showing **{len(filtered_list)}** reminders matching current criteria.")

    if not filtered_list:
        st.info("No reminders match your query. Try adjusting your filters or adding a new reminder!")
    else:
        now = datetime.now()
        for r in filtered_list:
            dyn_stat = r.dynamic_status(now)
            days_left = r.days_until_due(now)

            with st.container():
                col_status, col_info, col_due, col_actions = st.columns([1, 4, 2, 2])

                with col_status:
                    if r.is_completed:
                        st.markdown('<span class="status-completed">✓ Done</span>', unsafe_allow_html=True)
                    elif dyn_stat == "Overdue":
                        st.markdown('<span class="status-overdue">⚠️ Overdue</span>', unsafe_allow_html=True)
                    elif dyn_stat == "Due Today":
                        st.markdown('<span class="status-today">🔔 Today</span>', unsafe_allow_html=True)
                    else:
                        st.markdown('<span class="status-upcoming">⏳ Upcoming</span>', unsafe_allow_html=True)

                with col_info:
                    st.markdown(f"**{r.title}** `ID: {r.id}`")
                    if r.description:
                        st.caption(r.description)
                    p_badge = f'<span class="badge-{r.priority.lower()}">{r.priority}</span>'
                    st.markdown(f"{p_badge} &nbsp; 🏷️ `{r.category}`", unsafe_allow_html=True)

                with col_due:
                    st.write(f"📅 **{r.due_date}**")
                    if not r.is_completed:
                        if days_left < 0:
                            st.caption(f":red[{abs(days_left):.1f} days overdue]")
                        elif days_left == 0:
                            st.caption(":orange[Due today!]")
                        else:
                            st.caption(f":green[{days_left:.1f} days remaining]")
                    else:
                        st.caption(f"Resolved: {r.completed_at or 'Yes'}")

                with col_actions:
                    btn_label = "↩️ Reopen" if r.is_completed else "✔️ Complete"
                    if st.button(btn_label, key=f"tog_{r.id}", use_container_width=True):
                        engine.toggle_status(r.id)
                        st.rerun()

                    if st.button("🗑️ Delete", key=f"del_{r.id}", use_container_width=True):
                        engine.delete_reminder(r.id)
                        st.rerun()

                st.markdown("<hr style='margin: 8px 0; border: none; border-top: 1px solid #f1f5f9;'>", unsafe_allow_html=True)


# ==========================================
# VIEW 2: ADD NEW REMINDER
# ==========================================
elif menu_choice == "➕ Add Reminder":
    st.subheader("➕ Create a New Reminder")
    st.caption("All fields are validated in real time before persistence.")

    with st.form("add_reminder_form", clear_on_submit=True):
        col_t1, col_t2 = st.columns([3, 1])
        with col_t1:
            title_input = st.text_input("Reminder Title *", placeholder="e.g. Submit CS301 Project Milestone")
        with col_t2:
            category_input = st.selectbox("Category", [c.value for c in ReminderCategory], index=0)

        desc_input = st.text_area("Detailed Notes / Description (Optional)", placeholder="Add context, links, or instructions...")

        col_d1, col_d2, col_p = st.columns([2, 2, 2])
        with col_d1:
            due_date_input = st.date_input("Due Date *", min_value=date.today())
        with col_d2:
            due_time_input = st.time_input("Due Time", value=time(23, 59))
        with col_p:
            priority_input = st.selectbox("Priority", [p.value for p in Priority], index=1)

        submitted = st.form_submit_button("💾 Save Reminder", use_container_width=True)

        if submitted:
            due_combined = f"{due_date_input.strftime('%Y-%m-%d')} {due_time_input.strftime('%H:%M')}"
            
            # Defensive validation check
            ok_title, clean_title = validate_title(title_input)
            if not ok_title:
                st.error(f"Validation Error: {clean_title}")
            else:
                ok, msg, created = engine.add_reminder(
                    title=title_input,
                    due_date=due_combined,
                    category=category_input,
                    priority=priority_input,
                    description=desc_input,
                    allow_past=False
                )
                if ok and created:
                    st.success(f"✔ Successfully created reminder [{created.id}]: '{created.title}'!")
                    st.balloons()
                else:
                    st.error(f"Error: {msg}")


# ==========================================
# VIEW 3: EXECUTIVE SUMMARY & ANALYTICS
# ==========================================
elif menu_choice == "📊 Executive Summary":
    st.subheader("📊 Executive Summary & Analytics Dashboard")
    st.caption("Real-time aggregation of task velocity, category loads, and urgency horizons.")

    summary = ExecutiveAnalytics.generate_summary(engine.reminders)

    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        st.markdown("#### 🎯 Priority Distribution")
        df_prio = pd.DataFrame(
            list(summary["priority_breakdown"].items()),
            columns=["Priority", "Count"]
        )
        st.bar_chart(df_prio.set_index("Priority"), color="#3B82F6")

    with col_chart2:
        st.markdown("#### 🏷️ Reminders by Category")
        if summary["category_breakdown"]:
            df_cat = pd.DataFrame(
                list(summary["category_breakdown"].items()),
                columns=["Category", "Count"]
            )
            st.bar_chart(df_cat.set_index("Category"), color="#10B981")
        else:
            st.info("No category data available.")

    st.markdown("---")
    st.markdown("#### 📅 7-Day Upcoming Horizon")
    df_timeline = pd.DataFrame(
        list(summary["timeline_7d"].items()),
        columns=["Date", "Due Count"]
    )
    st.line_chart(df_timeline.set_index("Date"), color="#F59E0B")

    st.markdown("---")
    st.markdown("#### 📋 Executive Overview Table")
    metrics_table = [
        {"Key Performance Metric": "Total Tracked Reminders", "Value": str(summary["total_records"])},
        {"Key Performance Metric": "Completed Reminders", "Value": str(summary["completed_count"])},
        {"Key Performance Metric": "Active Pending Reminders", "Value": str(summary["pending_count"])},
        {"Key Performance Metric": "Completion Rate", "Value": f"{summary['completion_rate_pct']}%"},
        {"Key Performance Metric": "Overdue Items", "Value": str(summary["overdue_count"])},
        {"Key Performance Metric": "Overdue Deficit Index", "Value": f"{summary['overdue_rate_pct']}%"},
        {"Key Performance Metric": "Due Today", "Value": str(summary["due_today_count"])},
        {"Key Performance Metric": "Upcoming (Next 7 Days)", "Value": str(summary["upcoming_7d_count"])},
        {"Key Performance Metric": "Average Lead Time Runway", "Value": f"{summary['avg_lead_time_days']} days"},
        {"Key Performance Metric": "Critical Threshold Flags", "Value": str(summary["critical_alerts_count"])}
    ]
    st.dataframe(pd.DataFrame(metrics_table), use_container_width=True, hide_index=True)


# ==========================================
# VIEW 4: IMPORT / EXPORT & DATA MANAGEMENT
# ==========================================
elif menu_choice == "💾 Import / Export":
    st.subheader("💾 Multi-Format Export & Bulk Dataset Import")
    st.caption("Generate external audit reports or import legacy CSV datasets with row-by-row error logs.")

    tab_export, tab_import = st.tabs(["📤 Multi-Format Export", "📥 Bulk CSV Ingestion"])

    with tab_export:
        st.markdown("#### Export Current Data")
        st.write("Generate standardized files formatted for reporting, audits, or spreadsheets.")

        col_e1, col_e2, col_e3 = st.columns(3)

        with col_e1:
            st.markdown("##### 📄 Structured Markdown")
            st.caption("Full report with executive summary and markdown tables.")
            md_path = exporter.export_markdown(engine.reminders)
            with open(md_path, "r", encoding="utf-8") as f:
                md_content = f.read()
            st.download_button(
                "⬇️ Download Markdown (.md)",
                data=md_content,
                file_name="reminder_summary_report.md",
                mime="text/markdown",
                use_container_width=True
            )

        with col_e2:
            st.markdown("##### 📜 Chronological Audit Log")
            st.caption("Plain-text structured audit log with full record history.")
            log_path = exporter.export_audit_log(engine.reminders)
            with open(log_path, "r", encoding="utf-8") as f:
                log_content = f.read()
            st.download_button(
                "⬇️ Download Audit Log (.txt)",
                data=log_content,
                file_name="reminder_audit_log.txt",
                mime="text/plain",
                use_container_width=True
            )

        with col_e3:
            st.markdown("##### 📊 Normalized CSV")
            st.caption("Standardized spreadsheet format for Excel / Google Sheets.")
            csv_path = exporter.export_csv(engine.reminders)
            with open(csv_path, "r", encoding="utf-8") as f:
                csv_content = f.read()
            st.download_button(
                "⬇️ Download CSV (.csv)",
                data=csv_content,
                file_name="reminders_export.csv",
                mime="text/csv",
                use_container_width=True
            )

    with tab_import:
        st.markdown("#### Ingest Legacy CSV Dataset")
        st.write("Upload a CSV file containing reminder records. The engine validates each row and logs malformed entries.")

        uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])
        if uploaded_file is not None:
            temp_import_path = "data/_temp_import.csv"
            with open(temp_import_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            try:
                valid_items, error_rows, report_msg = BulkImporter.import_csv(temp_import_path)
                st.success(report_msg)

                if valid_items:
                    if st.button(f"📥 Confirm Import of {len(valid_items)} Valid Records"):
                        for item in valid_items:
                            engine.reminders.append(item)
                        engine.save()
                        st.success("Records added and persisted successfully!")
                        st.rerun()

                if error_rows:
                    st.warning(f"⚠️ {len(error_rows)} rows failed format validation:")
                    err_df = pd.DataFrame([
                        {"Row": e["row_number"], "Errors": "; ".join(e["errors"]), "Data": str(e["raw_data"])}
                        for e in error_rows
                    ])
                    st.dataframe(err_df, use_container_width=True)

            except Exception as ex:
                st.error(f"Bulk import error: {ex}")
            finally:
                if os.path.exists(temp_import_path):
                    try:
                        os.remove(temp_import_path)
                    except OSError:
                        pass
