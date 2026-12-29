# Testing and Validation Report
**Project:** Student Performance and Attendance Dashboard

This report documents all compulsory verification checks performed by [verify_calculations.py](../python/verify_calculations.py) after cleaning and analyzing the 50-student dataset.

---

## 1. Data Cleaning Verification
- **Raw Marks (`data/raw_marks.csv`):** 52 rows -> removed 2 duplicate `Student_ID` rows (`ABES105`, `ABES122`) -> 50 unique rows.
- **Raw Attendance (`data/raw_attendance.csv`):** 51 rows -> removed 1 duplicate `Student_ID` row (`ABES112`) -> 50 unique rows.
- **Missing Value Imputation (Rounded Median):**
  - `Internal_Marks` (missing for `ABES114`): imputed with median of present students = `23`.
  - `External_Marks` (missing for `ABES137`): imputed with median of present students = `54`.
  - `Attendance` (missing for `ABES108`, `ABES133`): imputed with median = `82%` (`Classes_Attended = 82`).
- **Post-Cleaning Null Check:** `0` missing values, `50` unique `Student_ID` records.

---

## 2. Hand-Check of 20 Student Records

| # | Student ID | Name | Exam Status | Internal | External | Total / % | Expected Grade | Computed Grade | Expected Result | Computed Result | Attendance | Attendance Status | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | ABES101 | Aarav Sharma | Present | 28 | 69 | 97 | A+ | A+ | Pass | Pass | 94% | Eligible | PASS |
| 2 | ABES103 | Rohan Gupta | Present | 28 | 66 | 94 | A+ | A+ | Pass | Pass | 92% | Eligible | PASS |
| 3 | ABES124 | Shreya Pandey | Present | 27 | 67 | 94 | A+ | A+ | Pass | Pass | 93% | Eligible | PASS |
| 4 | ABES121 | Devansh Mishra | Present | 26 | 64 | 90 | A+ | A+ | Pass | Pass | 90% | Eligible | PASS |
| 5 | ABES138 | Bhavna Arora | Present | 27 | 63 | 90 | A+ | A+ | Pass | Pass | 91% | Eligible | PASS |
| 6 | ABES148 | Zoya Khan | Present | 27 | 61 | 88 | A | A | Pass | Pass | 90% | Eligible | PASS |
| 7 | ABES102 | Ananya Verma | Present | 25 | 58 | 83 | A | A | Pass | Pass | 88% | Eligible | PASS |
| 8 | ABES113 | Siddharth Jain | Present | 23 | 55 | 78 | B | B | Pass | Pass | 83% | Eligible | PASS |
| 9 | ABES114 | Meera Iyer | Present | 23* | 54 | 77 | B | B | Pass | Pass | 80% | Eligible | PASS |
| 10 | ABES137 | Akash Choudhary | Present | 25 | 54* | 79 | B | B | Pass | Pass | 84% | Eligible | PASS |
| 11 | ABES108 | Ishita Nair | Present | 26 | 60 | 86 | A | A | Pass | Pass | 82%* | Eligible | PASS |
| 12 | ABES133 | Varun Khanna | Present | 24 | 52 | 76 | B | B | Pass | Pass | 82%* | Eligible | PASS |
| 13 | ABES115 | Karan Kapoor | Present | 20 | 48 | 68 | C | C | Pass | Pass | 72% | Low Attendance | PASS |
| 14 | ABES123 | Harsh Vardhan | Present | 19 | 46 | 65 | C | C | Pass | Pass | 74% | Low Attendance | PASS |
| 15 | ABES117 | Rahul Saxena | Present | 18 | 40 | 58 | D | D | Pass | Pass | 75% | Eligible | PASS |
| 16 | ABES107 | Aditya Joshi | Present | 16 | 38 | 54 | D | D | Pass | Pass | 68% | Low Attendance | PASS |
| 17 | ABES119 | Nikhil Bansal | Present | 15 | 31 | 46 | F | F | Fail | Fail | 64% | Low Attendance | PASS |
| 18 | ABES126 | Aditi Chauhan | Present | 14 | 29 | 43 | F | F | Fail | Fail | 61% | Low Attendance | PASS |
| 19 | ABES110 | Neha Kulkarni | Absent | 16 | 0 | 16 | AB | AB | Absent | Absent | 58% | Low Attendance | PASS |
| 20 | ABES128 | Simran Kaur | Absent | 14 | 0 | 14 | AB | AB | Absent | Absent | 55% | Low Attendance | PASS |

*\*Values marked with an asterisk were missing in the raw CSV files and imputed using the rounded median.*

---

## 3. Absent Student Handling Verification
- **Expected Absent Students:** `ABES110` (Neha Kulkarni), `ABES128` (Simran Kaur), `ABES144` (Komal Thakur).
- **Verified Behavior:** In both Python (`assign_grade_and_result`) and PL/SQL (`calculate_student_grades`), `Exam_Status = 'Absent'` is checked **before** percentage bands. All 3 students received `Grade = 'AB'` and `Result = 'Absent'` and are excluded from the Pass count (`43/50 = 86.0%`).

---

## 4. Low Attendance (< 75%) Verification
- **Total Flagged Students:** `11` students (`ABES128`: 55%, `ABES110`: 58%, `ABES144`: 60%, `ABES126`: 61%, `ABES119`: 64%, `ABES139`: 66%, `ABES107`: 68%, `ABES135`: 70%, `ABES147`: 71%, `ABES115`: 72%, `ABES123`: 74%).
- **Boundary Check:**
  - `ABES123` (`74%`) -> `Low Attendance`
  - `ABES117` (`75%`) -> `Eligible`

---

## 5. Tied Student Ranking Verification
- **Method:** Python `rank(method="min", ascending=False)` and Oracle SQL `RANK() OVER (ORDER BY m.total_marks DESC)`.
- **Observed Ties:**
  - `ABES103` (Rohan Gupta) and `ABES124` (Shreya Pandey) both scored `94` -> both assigned **Rank 4**, next student `ABES111` (92) assigned **Rank 6**.
  - `ABES121` (Devansh Mishra) and `ABES138` (Bhavna Arora) both scored `90` -> both assigned **Rank 8**, next student `ABES148` (88) assigned **Rank 10**.

---

## 6. Python vs SQL Calculation Comparison
> **Environment Note:** Oracle Database is not installed on this local machine, so the SQL verification script (`python/verify_calculations.py`) loaded the exact `sql/02_insert_data.sql` statements into SQLite and executed the SQL-equivalent grading and KPI queries matching `sql/03_plsql_grade_procedure.sql` and `sql/04_analysis_queries.sql`.

| Metric / Check | Python Output | SQL Query Output | Match |
|---|---|---|---|
| Total Students | 50 | 50 | YES |
| Average Marks | 71.50 | 71.50 | YES |
| Pass Percentage | 86.0% | 86.0% | YES |
| Average Attendance | 80.42% | 80.42% | YES |
| Number of Toppers (A+) | 9 | 9 | YES |
| Low Attendance (< 75%) | 11 | 11 | YES |
| Absent Students | 3 | 3 | YES |
| Per-Student Grade & Result (50/50 rows) | 50/50 exact | 50/50 exact | YES |
| Subject-wise Average Marks (5/5 subjects) | Exact match | Exact match | YES |

**Overall Verification Status:** **PASSED (5/5 automated check groups passed in `python/verify_calculations.py`)**
