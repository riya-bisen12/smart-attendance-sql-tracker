# 📊 Smart Attendance & SQL Bunk Tracker

An interactive web application built with **Python, SQLite (SQL), Pandas, and Streamlit** that helps students track subject-wise attendance and calculate safe bunk allowances or classes required to meet a target percentage (e.g., 75%).

## ✨ Key Features
* **Persistent SQLite Database:** Uses parameterized SQL queries (`CREATE TABLE`, `INSERT ... ON CONFLICT`, `UPDATE`, `DELETE`, and `SELECT`) to store and update subject records reliably.
* **Smart Criteria Calculator:** Dynamically computes exact classes you can skip safely or consecutive classes needed to recover attendance based on an adjustable target slider (60%–90%).
* **One-Click Daily Logging:** Increment attended or missed classes directly from each subject card with real-time progress bars.
* **Visual Analytics:** Aggregates overall attendance KPIs and renders a subject-wise comparison bar chart using Pandas and Streamlit.

## 🛠️ Tech Stack
* **Language:** Python 3
* **Database:** SQLite (`sqlite3`)
* **Data Processing:** Pandas
* **Frontend / Deployment:** Streamlit & Streamlit Community Cloud

## 🚀 Run Locally
```bash
pip install -r requirements.txt
streamlit run attendance_tracker.py
