import streamlit as st
import pandas as pd
from datetime import datetime

from database import (
    initialize_db,
    add_teacher, get_teachers, delete_teacher,
    add_subject, get_subjects, delete_subject,
    add_classroom, get_classrooms, delete_classroom,
    save_timetable, get_timetable, get_generation_log,
    clear_all_data,
)
from scheduler import generate_timetable, get_schedule_stats, DAYS, TIME_SLOTS

# ─────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Timetable Generator",
    page_icon="🗓️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────
# CUSTOM CSS  — Dark academic theme (inspired by BlockTrust style)
# ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ─── Base ─── */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #050d1a;
    color: #dce8f5;
    font-family: 'Segoe UI', sans-serif;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0a1628 0%, #050d1a 100%);
    border-right: 1px solid #1a3a5c;
}
[data-testid="stSidebar"] * { color: #a8c4de !important; }

/* ─── Headings ─── */
h1 { color: #38bdf8 !important; font-family: 'Courier New', monospace; letter-spacing: 2px; }
h2 { color: #38bdf8 !important; border-bottom: 1px solid #1a3a5c; padding-bottom: 8px; }
h3 { color: #7dd3fc !important; }

/* ─── Metric cards ─── */
[data-testid="metric-container"] {
    background: linear-gradient(135deg, #0a1628, #0a2040);
    border: 1px solid #38bdf822;
    border-radius: 12px;
    padding: 16px;
    box-shadow: 0 0 20px #38bdf812;
}
[data-testid="stMetricValue"] { color: #38bdf8 !important; font-weight: 700; }
[data-testid="stMetricLabel"] { color: #7dd3fc !important; }

/* ─── Buttons ─── */
.stButton > button {
    background: linear-gradient(135deg, #1d5fa8, #0e3d7a);
    color: white; border: 1px solid #38bdf855;
    border-radius: 8px; font-weight: 600;
    transition: all 0.3s ease;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #38bdf8, #1d5fa8);
    box-shadow: 0 0 20px #38bdf855;
    transform: translateY(-1px);
}

/* ─── Inputs ─── */
.stTextInput > div > div > input,
.stNumberInput input,
.stSelectbox > div > div,
.stTextArea textarea {
    background: #0a1628 !important;
    border: 1px solid #1a3a5c !important;
    color: #dce8f5 !important;
    border-radius: 8px !important;
}

/* ─── DataFrames ─── */
[data-testid="stDataFrame"] { background: #0a1628; border-radius: 10px; }

/* ─── Alerts ─── */
.stAlert { border-radius: 10px; border-left: 4px solid; }

/* ─── Divider ─── */
hr { border-color: #1a3a5c !important; }

/* ─── Info card ─── */
.info-card {
    background: linear-gradient(135deg, #0a1628, #0a2040);
    border: 1px solid #38bdf822;
    border-radius: 12px;
    padding: 20px;
    margin: 10px 0;
    box-shadow: 0 0 15px #38bdf808;
}

/* ─── Status badges ─── */
.badge-green  { color: #22c55e; font-weight: 700; }
.badge-yellow { color: #eab308; font-weight: 700; }
.badge-red    { color: #ef4444; font-weight: 700; }

/* ─── Header animation ─── */
.app-header {
    font-family: 'Courier New', monospace;
    font-size: 13px;
    color: #38bdf888;
    letter-spacing: 3px;
    text-align: center;
    animation: glow 3s infinite;
}
@keyframes glow { 0%,100%{opacity:0.5} 50%{opacity:1} }

/* ─── Timetable cell ─── */
.tt-cell {
    font-family: 'Courier New', monospace;
    font-size: 11px;
    color: #38bdf8aa;
    background: #0a1628;
    padding: 4px 8px;
    border-radius: 4px;
    border: 1px solid #1a3a5c;
}

/* ─── Tab styling ─── */
.stTabs [data-baseweb="tab"] {
    background: #0a1628;
    border-radius: 8px 8px 0 0;
    color: #7dd3fc;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #1d5fa8, #0e3d7a) !important;
    color: white !important;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────
# DATABASE INIT
# ─────────────────────────────────────────────────────────────────
initialize_db()

# ─────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────
st.sidebar.markdown('<div class="app-header">⟦ AI TIMETABLE GENERATOR ⟧</div>', unsafe_allow_html=True)
st.sidebar.markdown("---")

menu = st.sidebar.radio(
    "Navigation",
    [
        "🏠  Dashboard",
        "👨‍🏫  Manage Teachers",
        "📚  Manage Subjects",
        "🏫  Manage Classrooms",
        "⚙️  Generate Timetable",
        "📋  View Timetable",
        "📊  Analytics",
        "🗄️  Admin / Reset",
    ]
)

st.sidebar.markdown("---")

# Live sidebar stats
try:
    total_teachers   = len(get_teachers())
    total_subjects   = len(get_subjects())
    total_classrooms = len(get_classrooms())
    total_slots      = len(get_timetable())
except:
    total_teachers = total_subjects = total_classrooms = total_slots = 0

st.sidebar.markdown(f"""
<div style='font-family:Courier New; font-size:12px; color:#7dd3fc; line-height:2.2'>
👨‍🏫 Teachers: <b style='color:#38bdf8'>{total_teachers}</b><br>
📚 Subjects: <b style='color:#38bdf8'>{total_subjects}</b><br>
🏫 Classrooms: <b style='color:#38bdf8'>{total_classrooms}</b><br>
🗓️ Scheduled Slots: <b style='color:#38bdf8'>{total_slots}</b>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style='font-size:11px; color:#3a6a9a; text-align:center'>
AI-Based Time Table Generator<br>
Diljith Krishna U | 23UGAI019<br>
AJK College of Arts & Science<br>
B.Sc. AI & ML — March 2026
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
# PAGE : DASHBOARD
# ══════════════════════════════════════════════════════════════════
if menu == "🏠  Dashboard":
    st.title("🗓️ AI-Based Time Table Generator")
    st.markdown("**Intelligent · Conflict-Free · Automated · Academic Scheduling**")
    st.markdown("---")

    # KPI row
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("👨‍🏫 Teachers",       total_teachers)
    c2.metric("📚 Subjects",        total_subjects)
    c3.metric("🏫 Classrooms",      total_classrooms)
    c4.metric("🗓️ Timetable Slots", total_slots)

    st.markdown("---")

    # Charts
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("📊 Subject Weekly Frequency")
        subjects = get_subjects()
        if subjects:
            df_sub = pd.DataFrame(subjects, columns=["ID","Name","Frequency","Added"])
            st.bar_chart(df_sub.set_index("Name")["Frequency"])
        else:
            st.info("No subjects added yet.")

    with col_b:
        st.subheader("🏫 Classroom Capacity Overview")
        rooms = get_classrooms()
        if rooms:
            df_room = pd.DataFrame(rooms, columns=["ID","Room Name","Capacity","Added"])
            st.bar_chart(df_room.set_index("Room Name")["Capacity"])
        else:
            st.info("No classrooms added yet.")

    st.markdown("---")

    # Generation log
    st.subheader("🕒 Recent Generation History")
    logs = get_generation_log()
    if logs:
        df_log = pd.DataFrame(logs, columns=["ID","Generated At","Total Slots","Status"])
        df_log.drop(columns=["ID"], inplace=True)
        st.dataframe(df_log.head(8), use_container_width=True)
    else:
        st.info("No timetable has been generated yet.")

    st.markdown("---")

    # How it works
    st.subheader("💡 How the AI Scheduler Works")
    cols = st.columns(4)
    steps = [
        ("📥", "Step 1", "Enter teachers, subjects & classrooms through the management pages."),
        ("🧠", "Step 2", "AI engine sorts subjects by frequency and applies greedy heuristic scheduling."),
        ("⚙️", "Step 3", "Constraint satisfaction checks prevent teacher/room clashes automatically."),
        ("📋", "Step 4", "Conflict-free timetable displayed with pivot view and CSV export."),
    ]
    for col, (icon, label, desc) in zip(cols, steps):
        col.markdown(f"""
        <div class='info-card' style='text-align:center'>
        <h2 style='font-size:30px;margin:0'>{icon}</h2>
        <b style='color:#38bdf8'>{label}</b><br><br>
        <small style='color:#a8c4de'>{desc}</small>
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
# PAGE : MANAGE TEACHERS
# ══════════════════════════════════════════════════════════════════
elif menu == "👨‍🏫  Manage Teachers":
    st.title("👨‍🏫 Manage Teachers")
    st.markdown("Add teachers and specify the subjects they are qualified to teach.")
    st.markdown("---")

    tab_add, tab_view = st.tabs(["➕  Add Teacher", "📋  View All Teachers"])

    with tab_add:
        st.subheader("Add a New Teacher")
        col1, col2 = st.columns(2)
        with col1:
            t_name = st.text_input("Teacher Full Name", placeholder="e.g. Dr. Arun Kumar")
            t_subj = st.text_input(
                "Subjects Taught (comma separated)",
                placeholder="e.g. Mathematics, Statistics"
            )
        with col2:
            st.markdown("""
            <div class='info-card'>
            <b style='color:#38bdf8'>📌 Important Notes</b><br><br>
            ✅ Subject names must match exactly with subject list<br>
            ✅ Use commas to separate multiple subjects<br>
            ✅ One teacher can teach multiple subjects<br>
            ✅ Multiple teachers can share same subject
            </div>
            """, unsafe_allow_html=True)

        if st.button("💾 Save Teacher", type="primary"):
            if t_name.strip() and t_subj.strip():
                add_teacher(t_name.strip(), t_subj.strip())
                st.success(f"✅ Teacher **{t_name}** added successfully!")
            else:
                st.error("❌ Please fill both Name and Subjects fields.")

    with tab_view:
        teachers = get_teachers()
        if teachers:
            st.subheader(f"All Teachers ({len(teachers)} records)")
            df = pd.DataFrame(teachers, columns=["ID", "Name", "Subjects", "Added At"])
            st.dataframe(df, use_container_width=True)

            st.markdown("---")
            st.subheader("🗑️ Delete a Teacher")
            col_d1, col_d2 = st.columns(2)
            with col_d1:
                del_id = st.number_input("Enter Teacher ID to Delete", min_value=1, step=1, value=1)
            with col_d2:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("🗑️ Delete Teacher"):
                    delete_teacher(int(del_id))
                    st.warning(f"Teacher ID {del_id} deleted.")
                    st.rerun()
        else:
            st.info("No teachers added yet. Use the 'Add Teacher' tab.")


# ══════════════════════════════════════════════════════════════════
# PAGE : MANAGE SUBJECTS
# ══════════════════════════════════════════════════════════════════
elif menu == "📚  Manage Subjects":
    st.title("📚 Manage Subjects")
    st.markdown("Define subjects and their weekly class frequency.")
    st.markdown("---")

    tab_add, tab_view = st.tabs(["➕  Add Subject", "📋  View All Subjects"])

    with tab_add:
        st.subheader("Add a New Subject")
        col1, col2 = st.columns(2)
        with col1:
            s_name = st.text_input("Subject Name", placeholder="e.g. Mathematics")
            s_freq = st.number_input(
                "Weekly Frequency (classes per week)",
                min_value=1, max_value=10, value=4
            )
        with col2:
            st.markdown(f"""
            <div class='info-card'>
            <b style='color:#38bdf8'>📋 Frequency Guide</b><br><br>
            🟢 <b>5 classes/week</b> — Core subjects (Math, Science)<br>
            🟡 <b>4 classes/week</b> — Major subjects (CS, AI)<br>
            🟡 <b>3 classes/week</b> — Minor subjects (English)<br>
            🔵 <b>2 classes/week</b> — Elective subjects<br>
            🔵 <b>1 class/week</b>  — Special / Lab sessions<br><br>
            <small style='color:#7dd3fc'>Total slots available: {len(DAYS)} days × {len(TIME_SLOTS)} slots = {len(DAYS)*len(TIME_SLOTS)} per week</small>
            </div>
            """, unsafe_allow_html=True)

        if st.button("💾 Save Subject", type="primary"):
            if s_name.strip():
                add_subject(s_name.strip(), int(s_freq))
                st.success(f"✅ Subject **{s_name}** added with frequency **{s_freq}**.")
            else:
                st.error("❌ Please enter a subject name.")

    with tab_view:
        subjects = get_subjects()
        if subjects:
            st.subheader(f"All Subjects ({len(subjects)} records)")
            df = pd.DataFrame(subjects, columns=["ID", "Name", "Weekly Frequency", "Added At"])
            st.dataframe(df, use_container_width=True)

            total_freq = sum(s["frequency"] for s in subjects)
            max_slots  = len(DAYS) * len(TIME_SLOTS)
            col_s1, col_s2, col_s3 = st.columns(3)
            col_s1.metric("Total Subject Types", len(subjects))
            col_s2.metric("Total Classes/Week",   total_freq)
            col_s3.metric("Available Slots/Week",  max_slots)

            st.markdown("---")
            st.subheader("🗑️ Delete a Subject")
            col_d1, col_d2 = st.columns(2)
            with col_d1:
                del_id = st.number_input("Enter Subject ID to Delete", min_value=1, step=1, value=1)
            with col_d2:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("🗑️ Delete Subject"):
                    delete_subject(int(del_id))
                    st.warning(f"Subject ID {del_id} deleted.")
                    st.rerun()
        else:
            st.info("No subjects added yet. Use the 'Add Subject' tab.")


# ══════════════════════════════════════════════════════════════════
# PAGE : MANAGE CLASSROOMS
# ══════════════════════════════════════════════════════════════════
elif menu == "🏫  Manage Classrooms":
    st.title("🏫 Manage Classrooms")
    st.markdown("Register classrooms and their seating capacities.")
    st.markdown("---")

    tab_add, tab_view = st.tabs(["➕  Add Classroom", "📋  View All Classrooms"])

    with tab_add:
        st.subheader("Add a New Classroom")
        col1, col2 = st.columns(2)
        with col1:
            r_name = st.text_input("Room Name / Number", placeholder="e.g. Room A101")
            r_cap  = st.number_input("Seating Capacity", min_value=10, max_value=500, value=60)
        with col2:
            st.markdown("""
            <div class='info-card'>
            <b style='color:#38bdf8'>🏫 Room Types</b><br><br>
            🔵 <b>Lecture Hall</b> — 60–120 seats<br>
            🟢 <b>Classroom</b>   — 30–60 seats<br>
            🟡 <b>Lab</b>         — 20–40 seats<br>
            🟠 <b>Seminar Hall</b>— 80–200 seats<br><br>
            <small style='color:#7dd3fc'>The scheduler assigns rooms without checking capacity against class strength in this version.</small>
            </div>
            """, unsafe_allow_html=True)

        if st.button("💾 Save Classroom", type="primary"):
            if r_name.strip():
                add_classroom(r_name.strip(), int(r_cap))
                st.success(f"✅ Classroom **{r_name}** added with capacity **{r_cap}**.")
            else:
                st.error("❌ Please enter a room name.")

    with tab_view:
        rooms = get_classrooms()
        if rooms:
            st.subheader(f"All Classrooms ({len(rooms)} records)")
            df = pd.DataFrame(rooms, columns=["ID", "Room Name", "Capacity", "Added At"])
            st.dataframe(df, use_container_width=True)

            total_cap = sum(r["capacity"] for r in rooms)
            col_r1, col_r2 = st.columns(2)
            col_r1.metric("Total Classrooms",    len(rooms))
            col_r2.metric("Total Seating Capacity", total_cap)

            st.markdown("---")
            st.subheader("🗑️ Delete a Classroom")
            col_d1, col_d2 = st.columns(2)
            with col_d1:
                del_id = st.number_input("Enter Room ID to Delete", min_value=1, step=1, value=1)
            with col_d2:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("🗑️ Delete Classroom"):
                    delete_classroom(int(del_id))
                    st.warning(f"Classroom ID {del_id} deleted.")
                    st.rerun()
        else:
            st.info("No classrooms added yet. Use the 'Add Classroom' tab.")


# ══════════════════════════════════════════════════════════════════
# PAGE : GENERATE TIMETABLE
# ══════════════════════════════════════════════════════════════════
elif menu == "⚙️  Generate Timetable":
    st.title("⚙️ Generate Timetable")
    st.markdown("Run the AI scheduling engine to produce a conflict-free weekly timetable.")
    st.markdown("---")

    # Pre-flight summary
    teachers   = get_teachers()
    subjects   = get_subjects()
    classrooms = get_classrooms()

    col1, col2, col3 = st.columns(3)
    col1.metric("👨‍🏫 Teachers Ready",    len(teachers),   delta="✅" if teachers else "⚠️")
    col2.metric("📚 Subjects Ready",     len(subjects),   delta="✅" if subjects else "⚠️")
    col3.metric("🏫 Classrooms Ready",   len(classrooms), delta="✅" if classrooms else "⚠️")

    st.markdown("---")

    # Warnings before generation
    if not teachers or not subjects or not classrooms:
        st.warning("⚠️ You need at least 1 Teacher, 1 Subject, and 1 Classroom before generating.")

    total_freq = sum(s["frequency"] for s in subjects)
    max_slots  = len(DAYS) * len(TIME_SLOTS)
    if total_freq > max_slots:
        st.error(f"❌ Total weekly frequency ({total_freq}) exceeds available slots ({max_slots}). Reduce frequencies.")

    st.markdown(f"""
    <div class='info-card'>
    <b style='color:#38bdf8'>🧠 AI Scheduling Engine — How It Works</b><br><br>
    <b>Algorithm:</b> Greedy Heuristic + Constraint Satisfaction<br>
    <b>Days:</b> {', '.join(DAYS)}<br>
    <b>Time Slots:</b> {', '.join(TIME_SLOTS)}<br>
    <b>Total Available Slots:</b> {max_slots} per week<br>
    <b>Total Requested Slots:</b> {total_freq} per week<br><br>
    <small style='color:#7dd3fc'>Subjects with higher frequency are scheduled first. Teacher and room conflicts are automatically resolved.</small>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    if st.button("🚀 Generate Timetable Now", type="primary"):
        if not teachers or not subjects or not classrooms:
            st.error("❌ Cannot generate. Please add teachers, subjects, and classrooms first.")
        else:
            with st.spinner("🧠 AI engine is generating the optimal timetable..."):
                schedule, message = generate_timetable()

            if schedule is None:
                st.error(message)
            else:
                save_timetable(schedule)
                if message:  # warning, not fatal
                    st.warning(message)
                else:
                    st.success(f"✅ Timetable generated successfully! **{len(schedule)} slots** scheduled.")

                # Show quick preview
                teacher_load, subject_count = get_schedule_stats(schedule)
                st.markdown("---")
                st.subheader("📊 Generation Summary")
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown("**Teacher Load (periods/week):**")
                    df_tl = pd.DataFrame(list(teacher_load.items()), columns=["Teacher", "Periods"])
                    st.dataframe(df_tl, use_container_width=True)
                with c2:
                    st.markdown("**Subject Coverage (slots assigned):**")
                    df_sc = pd.DataFrame(list(subject_count.items()), columns=["Subject", "Slots"])
                    st.dataframe(df_sc, use_container_width=True)

                st.info("✅ Go to **📋 View Timetable** to see the full schedule and export it.")


# ══════════════════════════════════════════════════════════════════
# PAGE : VIEW TIMETABLE
# ══════════════════════════════════════════════════════════════════
elif menu == "📋  View Timetable":
    st.title("📋 View Generated Timetable")
    st.markdown("Pivot view of the weekly schedule organized by time slot and day.")
    st.markdown("---")

    rows = get_timetable()

    if not rows:
        st.warning("⚠️ No timetable found. Please go to ⚙️ Generate Timetable first.")
    else:
        df = pd.DataFrame(rows, columns=["ID", "Day", "Slot", "Subject", "Teacher", "Room", "Generated At"])
        df.drop(columns=["ID"], inplace=True)

        # Metrics
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("📅 Total Slots",      len(df))
        c2.metric("📚 Unique Subjects",  df["Subject"].nunique())
        c3.metric("👨‍🏫 Teachers Used",  df["Teacher"].nunique())
        c4.metric("🏫 Rooms Used",        df["Room"].nunique())
        st.markdown("---")

        # ── Tab: Pivot Table ──
        tab1, tab2, tab3 = st.tabs(["📊  Pivot View", "📄  Full Table", "📤  Download"])

        with tab1:
            st.subheader("Weekly Timetable — Pivot (Slot × Day)")
            df["Cell"] = df["Subject"] + "\n" + df["Teacher"] + "\n[" + df["Room"] + "]"
            pivot = df.pivot_table(
                index="Slot",
                columns="Day",
                values="Cell",
                aggfunc=lambda x: " | ".join(x)
            )
            # Re-order days
            day_order = [d for d in DAYS if d in pivot.columns]
            pivot = pivot.reindex(columns=day_order)
            pivot = pivot.reindex(TIME_SLOTS)
            pivot.fillna("—", inplace=True)
            st.dataframe(pivot, use_container_width=True)

        with tab2:
            st.subheader("Complete Timetable Records")
            display_df = df.drop(columns=["Cell"]) if "Cell" in df.columns else df
            st.dataframe(display_df.sort_values(["Day","Slot"]).reset_index(drop=True), use_container_width=True)

        with tab3:
            st.subheader("Export Timetable")
            export_df = df.drop(columns=["Cell"]) if "Cell" in df.columns else df
            csv = export_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="⬇️ Download Full Timetable as CSV",
                data=csv,
                file_name=f"timetable_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
            )

            # Pivot CSV download too
            pivot_for_export = df.pivot_table(
                index="Slot",
                columns="Day",
                values="Subject",
                aggfunc=lambda x: " / ".join(x)
            )
            csv_pivot = pivot_for_export.to_csv().encode("utf-8")
            st.download_button(
                label="⬇️ Download Pivot View (Subject only) as CSV",
                data=csv_pivot,
                file_name=f"timetable_pivot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
            )
            st.info("💡 Open the CSV in Excel or Google Sheets for a formatted printable version.")


# ══════════════════════════════════════════════════════════════════
# PAGE : ANALYTICS
# ══════════════════════════════════════════════════════════════════
elif menu == "📊  Analytics":
    st.title("📊 Analytics & Insights")
    st.markdown("Detailed statistics about the generated timetable and input data.")
    st.markdown("---")

    rows = get_timetable()

    if not rows:
        st.warning("⚠️ No timetable data available. Generate a timetable first.")
    else:
        df = pd.DataFrame(rows, columns=["ID", "Day", "Slot", "Subject", "Teacher", "Room", "Generated At"])
        df.drop(columns=["ID"], inplace=True)

        # ── Teacher workload ──
        st.subheader("👨‍🏫 Teacher Workload (Periods per Week)")
        teacher_load = df.groupby("Teacher").size().reset_index(name="Periods")
        st.bar_chart(teacher_load.set_index("Teacher")["Periods"])
        st.dataframe(teacher_load.sort_values("Periods", ascending=False), use_container_width=True)

        st.markdown("---")

        # ── Subject distribution ──
        st.subheader("📚 Subject Distribution")
        subj_dist = df.groupby("Subject").size().reset_index(name="Slots Assigned")
        col_x, col_y = st.columns(2)
        with col_x:
            st.bar_chart(subj_dist.set_index("Subject")["Slots Assigned"])
        with col_y:
            subjects_data = get_subjects()
            if subjects_data:
                df_req = pd.DataFrame(subjects_data, columns=["ID","Name","Required","Added"])
                df_compare = subj_dist.merge(df_req[["Name","Required"]], left_on="Subject", right_on="Name", how="left")
                df_compare.rename(columns={"Slots Assigned": "Assigned", "Required": "Required"}, inplace=True)
                df_compare.drop(columns=["Name"], inplace=True)
                df_compare["Met?"] = df_compare.apply(
                    lambda r: "✅ Yes" if r["Assigned"] >= r["Required"] else f"⚠️ No ({r['Assigned']}/{r['Required']})", axis=1
                )
                st.dataframe(df_compare, use_container_width=True)

        st.markdown("---")

        # ── Day-wise slot distribution ──
        st.subheader("📅 Slots Per Day")
        day_dist = df.groupby("Day").size().reset_index(name="Slots")
        day_dist["Day"] = pd.Categorical(day_dist["Day"], categories=DAYS, ordered=True)
        day_dist = day_dist.sort_values("Day")
        st.bar_chart(day_dist.set_index("Day")["Slots"])

        st.markdown("---")

        # ── Room utilization ──
        st.subheader("🏫 Room Utilization")
        room_use = df.groupby("Room").size().reset_index(name="Times Used")
        st.dataframe(room_use.sort_values("Times Used", ascending=False), use_container_width=True)


# ══════════════════════════════════════════════════════════════════
# PAGE : ADMIN / RESET
# ══════════════════════════════════════════════════════════════════
elif menu == "🗄️  Admin / Reset":
    st.title("🗄️ Admin Panel")
    st.markdown("System management, data inspection, and reset options.")
    st.markdown("---")

    admin_tab1, admin_tab2, admin_tab3, admin_tab4 = st.tabs(
        ["📋  Raw Data View", "⏱️  Generation Log", "⚠️  Clear Timetable", "🔴  Full Reset"]
    )

    with admin_tab1:
        st.subheader("All Teachers")
        t_data = get_teachers()
        if t_data:
            st.dataframe(pd.DataFrame(t_data, columns=["ID","Name","Subjects","Added At"]), use_container_width=True)
        else:
            st.info("No teachers.")

        st.subheader("All Subjects")
        s_data = get_subjects()
        if s_data:
            st.dataframe(pd.DataFrame(s_data, columns=["ID","Name","Frequency","Added At"]), use_container_width=True)
        else:
            st.info("No subjects.")

        st.subheader("All Classrooms")
        r_data = get_classrooms()
        if r_data:
            st.dataframe(pd.DataFrame(r_data, columns=["ID","Room Name","Capacity","Added At"]), use_container_width=True)
        else:
            st.info("No classrooms.")

    with admin_tab2:
        st.subheader("Timetable Generation History")
        logs = get_generation_log()
        if logs:
            df_log = pd.DataFrame(logs, columns=["ID","Generated At","Total Slots","Status"])
            st.dataframe(df_log, use_container_width=True)
            st.metric("Total Generations", len(logs))
        else:
            st.info("No generation history found.")

    with admin_tab3:
        st.subheader("Clear Generated Timetable")
        st.warning("⚠️ This will delete all generated timetable entries but keep teachers, subjects, and classrooms.")
        if st.button("🗑️ Clear Timetable Only"):
            from database import get_connection
            conn = get_connection()
            conn.execute("DELETE FROM timetable")
            conn.commit()
            conn.close()
            st.success("✅ Timetable cleared. Teachers, subjects, and classrooms remain intact.")
            st.rerun()

    with admin_tab4:
        st.subheader("🔴 Full Database Reset")
        st.error("⛔ DANGER ZONE: This will permanently delete ALL data including teachers, subjects, classrooms, and timetable.")
        confirm = st.text_input("Type CONFIRM to proceed with full reset:")
        if st.button("🔴 FULL RESET", type="primary"):
            if confirm.strip().upper() == "CONFIRM":
                clear_all_data()
                initialize_db()  # Re-seed sample data
                st.success("✅ Full reset done. Sample data has been reloaded.")
                st.rerun()
            else:
                st.warning("⚠️ Type CONFIRM (all caps) to enable the reset button.")


# ─────────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<center><small style='color:#1e4a7a'>"
    "AI-Based Time Table Generator | Diljith Krishna U | Reg.No: 23UGAI019 | "
    "III B.Sc. Artificial Intelligence & Machine Learning | "
    "AJK College of Arts & Science, Coimbatore | Guided by Mrs. SANDRAMOL M. KAMAL, MCA, (PhD). | March 2026"
    "</small></center>",
    unsafe_allow_html=True,
)
