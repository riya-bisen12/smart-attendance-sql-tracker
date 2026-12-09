import sqlite3
import math
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Smart Attendance & SQL Tracker", page_icon="📊", layout="centered")

# --- 1. SQLite Database Setup (Real SQL Queries) ---
conn = sqlite3.connect("attendance_db.sqlite", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_name TEXT UNIQUE NOT NULL,
    attended INTEGER NOT NULL,
    total INTEGER NOT NULL
)
""")
conn.commit()

# --- Helper Functions ---
def add_or_update_subject(name: str, attended: int, total: int):
    cursor.execute("""
        INSERT INTO subjects (subject_name, attended, total)
        VALUES (?, ?, ?)
        ON CONFLICT(subject_name) DO UPDATE SET
            attended = excluded.attended,
            total = excluded.total
    """, (name.strip().title(), attended, total))
    conn.commit()

def mark_class(subject_name: str, present: bool):
    if present:
        cursor.execute(
            "UPDATE subjects SET attended = attended + 1, total = total + 1 WHERE subject_name = ?",
            (subject_name,),
        )
    else:
        cursor.execute(
            "UPDATE subjects SET total = total + 1 WHERE subject_name = ?",
            (subject_name,),
        )
    conn.commit()

def delete_subject(subject_name: str):
    cursor.execute("DELETE FROM subjects WHERE subject_name = ?", (subject_name,))
    conn.commit()

def bunk_calculator(attended: int, total: int, target: float):
    if total == 0:
        return 0.0, "No classes held yet."
    pct = (attended / total) * 100
    t = target / 100.0
    if pct >= target:
        # Max classes you can skip while staying >= target%
        can_bunk = math.floor((attended / t) - total)
        if can_bunk > 0:
            return pct, f"Safe! Aap next {can_bunk} classes bunk kar sakti hain."
        return pct, "On the border! Next class miss na karein."
    else:
        # Classes needed to reach target%
        needed = math.ceil(((t * total) - attended) / (1 - t))
        return pct, f"Shortage! {target:.0f}% ke liye next {needed} classes lagatar attend karein."

# --- 2. Streamlit UI ---
st.title("📊 Smart Attendance & Bunk Planner")
st.caption("Powered by Python, SQLite (SQL) & Pandas — Track subjects and 75% criteria effortlessly.")

target_pct = st.slider("🎯 Minimum Required Attendance (%)", min_value=60, max_value=90, value=75, step=5)

with st.expander("➕ Add / Update Subject Record", expanded=True):
    c1, c2, c3 = st.columns([2, 1, 1])
    subj_name = c1.text_input("Subject Name", placeholder="e.g., DBMS, Operating Systems")
    attended_cls = c2.number_input("Attended", min_value=0, value=18, step=1)
    total_cls = c3.number_input("Total Held", min_value=0, value=24, step=1)

    if st.button("Save Subject to SQL Database", use_container_width=True, type="primary"):
        if not subj_name.strip():
            st.warning("Please enter a subject name.")
        elif attended_cls > total_cls:
            st.error("Attended classes cannot be greater than Total classes!")
        else:
            add_or_update_subject(subj_name, int(attended_cls), int(total_cls))
            st.success(f"Saved '{subj_name.strip().title()}' in SQLite database!")
            st.rerun()

# --- 3. Load Data via SQL & Display Analytics ---
df = pd.read_sql_query("SELECT subject_name, attended, total FROM subjects ORDER BY subject_name", conn)

if df.empty:
    st.info("Abhi koi subject add nahi hua hai. Upar se apna pehla subject add karein!")
else:
    st.divider()
    total_att = int(df["attended"].sum())
    total_all = int(df["total"].sum())
    overall_pct = (total_att / total_all * 100) if total_all > 0 else 0.0

    m1, m2, m3 = st.columns(3)
    m1.metric("Overall Attendance", f"{overall_pct:.1f}%")
    m2.metric("Total Attended", f"{total_att} / {total_all}")
    m3.metric("Subjects Tracked", len(df))

    st.subheader("📚 Subject-Wise Status & Quick Actions")
    for _, row in df.iterrows():
        s_name = row["subject_name"]
        att = int(row["attended"])
        tot = int(row["total"])
        pct, advice = bunk_calculator(att, tot, target_pct)

        with st.container(border=True):
            top_l, top_r = st.columns([3, 1])
            top_l.markdown(f"**{s_name}** — `{att}/{tot}` classes (**{pct:.1f}%**)")
            if pct >= target_pct:
                top_r.success("Safe")
            else:
                top_r.error("Low")

            st.caption(advice)
            st.progress(min(pct / 100.0, 1.0))

            b1, b2, b3 = st.columns(3)
            if b1.button("✅ Present (+1)", key=f"p_{s_name}", use_container_width=True):
                mark_class(s_name, True)
                st.rerun()
            if b2.button("❌ Absent (+1)", key=f"a_{s_name}", use_container_width=True):
                mark_class(s_name, False)
                st.rerun()
            if b3.button("🗑️ Delete", key=f"d_{s_name}", use_container_width=True):
                delete_subject(s_name)
                st.rerun()

    st.subheader("📈 Attendance Comparison Chart")
    chart_df = df.copy()
    chart_df["Percentage"] = (chart_df["attended"] / chart_df["total"].replace(0, 1)) * 100
    st.bar_chart(chart_df.set_index("subject_name")["Percentage"])