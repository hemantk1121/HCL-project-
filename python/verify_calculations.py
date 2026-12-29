"""
Verification Script for Student Performance and Attendance Dashboard.
Validates:
1. 20 hand-checked student records (expected Grade, Result, Attendance Status)
2. Absent student handling
3. Low-attendance (< 75%) detection and boundary check (74% vs 75%)
4. Tied student rankings
5. Exact match between Python calculations and SQL query equivalents (from sql/02_insert_data.sql)
"""

import re
import sqlite3
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SQL_DIR = BASE_DIR / "sql"
OUTPUT_DIR = BASE_DIR / "outputs"


def expected_grade_result(internal, external, status):
    if status == "Absent":
        return ("AB", "Absent")
    total = internal + external
    if total >= 90:
        return ("A+", "Pass")
    if total >= 80:
        return ("A", "Pass")
    if total >= 70:
        return ("B", "Pass")
    if total >= 60:
        return ("C", "Pass")
    if total >= 50:
        return ("D", "Pass")
    return ("F", "Fail")


def run_verification():
    df = pd.read_csv(DATA_DIR / "cleaned_student_data.csv")
    assert len(df) == 50, f"Expected 50 cleaned rows, got {len(df)}"
    assert df["Student_ID"].nunique() == 50, "Duplicate Student_ID found in cleaned dataset"
    assert df.isnull().sum().sum() == 0, "Missing values found in cleaned dataset"

    # 1. Hand-checked 20 students (Student_ID -> (Total_Marks, Grade, Result, Attendance_Status))
    hand_checked_20 = {
        "ABES101": (97, "A+", "Pass", "Eligible"),        # Topper #1
        "ABES103": (94, "A+", "Pass", "Eligible"),        # Tied #4
        "ABES124": (94, "A+", "Pass", "Eligible"),        # Tied #4
        "ABES121": (90, "A+", "Pass", "Eligible"),        # Tied #8 (boundary 90)
        "ABES138": (90, "A+", "Pass", "Eligible"),        # Tied #8 (boundary 90)
        "ABES148": (88, "A", "Pass", "Eligible"),         # Grade A
        "ABES102": (83, "A", "Pass", "Eligible"),         # Grade A
        "ABES113": (78, "B", "Pass", "Eligible"),         # Grade B
        "ABES114": (77, "B", "Pass", "Eligible"),         # Missing Internal_Marks imputed to 23 -> 23+54=77
        "ABES137": (79, "B", "Pass", "Eligible"),         # Missing External_Marks imputed to 54 -> 25+54=79
        "ABES108": (86, "A", "Pass", "Eligible"),         # Missing Attendance imputed to 82%
        "ABES133": (76, "B", "Pass", "Eligible"),         # Missing Attendance imputed to 82%
        "ABES115": (68, "C", "Pass", "Low Attendance"),   # Grade C + Low Attendance (72%)
        "ABES123": (65, "C", "Pass", "Low Attendance"),   # Boundary Attendance 74%
        "ABES117": (58, "D", "Pass", "Eligible"),         # Boundary Attendance 75% + Grade D
        "ABES107": (54, "D", "Pass", "Low Attendance"),   # Grade D + Low Attendance (68%)
        "ABES119": (46, "F", "Fail", "Low Attendance"),   # Grade F (Present Fail)
        "ABES126": (43, "F", "Fail", "Low Attendance"),   # Grade F (Present Fail)
        "ABES110": (16, "AB", "Absent", "Low Attendance"),# Absent student
        "ABES128": (14, "AB", "Absent", "Low Attendance"),# Absent student
    }

    df_idx = df.set_index("Student_ID")
    for sid, (exp_tot, exp_grade, exp_res, exp_att) in hand_checked_20.items():
        row = df_idx.loc[sid]
        assert int(row["Total_Marks"]) == exp_tot, f"{sid} Total_Marks mismatch: {row['Total_Marks']} != {exp_tot}"
        assert row["Grade"] == exp_grade, f"{sid} Grade mismatch: {row['Grade']} != {exp_grade}"
        assert row["Result"] == exp_res, f"{sid} Result mismatch: {row['Result']} != {exp_res}"
        assert row["Attendance_Status"] == exp_att, f"{sid} Attendance_Status mismatch"
    print("[PASS] 1. Hand-checked 20 students: all 20 records match expected values.")

    # 2. Verify Absent student handling
    absent_rows = df[df["Exam_Status"] == "Absent"]
    assert list(absent_rows["Student_ID"]) == ["ABES110", "ABES128", "ABES144"]
    assert (absent_rows["Grade"] == "AB").all()
    assert (absent_rows["Result"] == "Absent").all()
    print("[PASS] 2. Absent student handling: 3 absent students marked Grade='AB', Result='Absent'.")

    # 3. Verify students below 75% attendance
    low_att = df[df["Attendance"] < 75]
    assert len(low_att) == 11, f"Expected 11 low-attendance students, got {len(low_att)}"
    assert int(df_idx.loc["ABES123", "Attendance"]) == 74 and df_idx.loc["ABES123", "Attendance_Status"] == "Low Attendance"
    assert int(df_idx.loc["ABES117", "Attendance"]) == 75 and df_idx.loc["ABES117", "Attendance_Status"] == "Eligible"
    print("[PASS] 3. Low-attendance (<75%) check: 11 students flagged; boundary 74% vs 75% verified.")

    # 4. Verify tied student rankings
    assert int(df_idx.loc["ABES103", "Rank"]) == 4 and int(df_idx.loc["ABES124", "Rank"]) == 4
    assert int(df_idx.loc["ABES111", "Rank"]) == 6  # Rank 5 skipped after tie at 4
    assert int(df_idx.loc["ABES121", "Rank"]) == 8 and int(df_idx.loc["ABES138", "Rank"]) == 8
    assert int(df_idx.loc["ABES148", "Rank"]) == 10 # Rank 9 skipped after tie at 8
    print("[PASS] 4. Tied student rankings verified (tie at Rank 4 -> next Rank 6; tie at Rank 8 -> next Rank 10).")

    # 5. Cross-check Python results against SQL script data (02_insert_data.sql) via SQLite
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE STUDENTS (
            student_id TEXT PRIMARY KEY,
            student_name TEXT NOT NULL,
            department TEXT NOT NULL,
            semester TEXT NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE MARKS (
            mark_id INTEGER PRIMARY KEY,
            student_id TEXT NOT NULL,
            subject TEXT NOT NULL,
            internal_marks REAL NOT NULL,
            external_marks REAL NOT NULL,
            total_marks REAL,
            percentage REAL,
            exam_status TEXT NOT NULL,
            grade TEXT,
            result TEXT
        );
    """)
    cur.execute("""
        CREATE TABLE ATTENDANCE (
            attendance_id INTEGER PRIMARY KEY,
            student_id TEXT NOT NULL,
            total_classes INTEGER NOT NULL,
            classes_attended INTEGER NOT NULL,
            attendance_pct REAL NOT NULL
        );
    """)

    insert_sql = (SQL_DIR / "02_insert_data.sql").read_text(encoding="utf-8")
    for line in insert_sql.splitlines():
        stmt = line.strip()
        if stmt.startswith("INSERT INTO"):
            cur.execute(stmt)

    # Apply the exact same grading logic as 03_plsql_grade_procedure.sql
    cur.execute("""
        UPDATE MARKS
        SET total_marks = internal_marks + external_marks,
            percentage  = ROUND(((internal_marks + external_marks) / 100.0) * 100.0, 2),
            grade = CASE
                WHEN UPPER(TRIM(exam_status)) = 'ABSENT' THEN 'AB'
                WHEN (internal_marks + external_marks) >= 90 THEN 'A+'
                WHEN (internal_marks + external_marks) >= 80 THEN 'A'
                WHEN (internal_marks + external_marks) >= 70 THEN 'B'
                WHEN (internal_marks + external_marks) >= 60 THEN 'C'
                WHEN (internal_marks + external_marks) >= 50 THEN 'D'
                ELSE 'F'
            END,
            result = CASE
                WHEN UPPER(TRIM(exam_status)) = 'ABSENT' THEN 'Absent'
                WHEN (internal_marks + external_marks) >= 50 THEN 'Pass'
                ELSE 'Fail'
            END;
    """)
    conn.commit()

    sql_kpi = cur.execute("""
        SELECT
            COUNT(*),
            ROUND(AVG(m.total_marks), 2),
            ROUND(SUM(CASE WHEN m.result = 'Pass' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2),
            ROUND(AVG(a.attendance_pct), 2),
            SUM(CASE WHEN m.percentage >= 90 AND m.exam_status = 'Present' THEN 1 ELSE 0 END),
            SUM(CASE WHEN a.attendance_pct < 75 THEN 1 ELSE 0 END),
            SUM(CASE WHEN m.exam_status = 'Absent' THEN 1 ELSE 0 END)
        FROM MARKS m
        JOIN ATTENDANCE a ON m.student_id = a.student_id;
    """).fetchone()

    summary_df = pd.read_csv(OUTPUT_DIR / "summary_metrics.csv").set_index("Metric")["Value"]
    assert sql_kpi[0] == int(summary_df["Total Students"])
    assert sql_kpi[1] == float(summary_df["Average Marks"])
    assert sql_kpi[2] == float(summary_df["Pass Percentage"])
    assert sql_kpi[3] == float(summary_df["Average Attendance"])
    assert sql_kpi[4] == int(summary_df["Number of Toppers"])
    assert sql_kpi[5] == int(summary_df["Low Attendance Students"])
    assert sql_kpi[6] == int(summary_df["Absent Students"])

    # Compare per-student grades & totals between SQL and Python CSV
    sql_rows = cur.execute("""
        SELECT student_id, total_marks, percentage, grade, result
        FROM MARKS
        ORDER BY student_id;
    """).fetchall()
    for sid, tot, pct, grd, res in sql_rows:
        py_row = df_idx.loc[sid]
        assert int(tot) == int(py_row["Total_Marks"])
        assert float(pct) == float(py_row["Percentage"])
        assert grd == py_row["Grade"]
        assert res == py_row["Result"]

    # Verify subject averages match
    sql_subj = cur.execute("""
        SELECT subject, ROUND(AVG(total_marks), 2)
        FROM MARKS
        GROUP BY subject
        ORDER BY subject;
    """).fetchall()
    py_subj = df.groupby("Subject")["Total_Marks"].mean().round(2).to_dict()
    for subj, avg_val in sql_subj:
        assert avg_val == py_subj[subj], f"Subject {subj} mismatch: {avg_val} != {py_subj[subj]}"

    conn.close()
    print("[PASS] 5. Python and SQL calculations match 100% across all 50 students and all KPIs.")
    print("\nALL VERIFICATION CHECKS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    run_verification()
