# Project Documentation: Student Performance and Attendance Dashboard

**Course:** B.Tech 2nd Year (ABES College Project)  
**Domain:** Data Analytics  

---

## 1. Problem Statement
Academic departments often store student internal marks, end-semester external marks, and attendance registers in separate spreadsheets or registers. Because these records frequently contain missing entries, duplicate student rows, and inconsistent formatting, faculty and coordinators find it difficult to quickly identify:
- Students at risk of failing or detention due to attendance below 75%.
- Subject-wise performance bottlenecks.
- Top-performing students (including tied scores) and absent candidates.

This project solves the problem by building a clean, beginner-friendly analytics pipeline using **Python**, **Oracle SQL / PL/SQL**, and **Microsoft Power BI**.

---

## 2. Project Objectives
1. Combine separate raw marks and attendance CSV datasets into a single clean dataset by removing duplicates and imputing missing values.
2. Calculate total marks, percentage, grade, pass/fail status, attendance eligibility, and student rankings in Python.
3. Design normalized relational tables (`STUDENTS`, `MARKS`, `ATTENDANCE`) in Oracle SQL with primary and foreign keys.
4. Implement an Oracle PL/SQL stored procedure to compute grades automatically and handle absent students properly.
5. Build an interactive, clean white-and-green Power BI dashboard with KPI cards, analytical charts, and slicers for Department, Subject, and Semester.
6. Validate all calculations across Python and SQL using hand-checked test cases.

---

## 3. Methodology
The project follows a standard 5-stage Data Analytics workflow:

1. **Data Collection:** Separate raw CSV files (`data/raw_marks.csv` and `data/raw_attendance.csv`) containing 50 students across 4 departments (`CSE`, `IT`, `ECE`, `ME`), 2 semesters (`Sem 3`, `Sem 4`), and 5 subjects (`Data Structures`, `DBMS`, `Operating Systems`, `Python Programming`, `Computer Networks`).
2. **Data Cleaning & Transformation (Python):**
   - Load both CSVs using `pandas`.
   - Merge records on `Student_ID`.
   - Remove duplicate `Student_ID` records (`keep='first'`).
   - Impute missing marks/attendance using rounded median values.
   - Compute `Total_Marks`, `Percentage`, `Grade`, `Result`, `Attendance_Status`, and `Rank`.
3. **Database Storage & Procedural Logic (Oracle SQL & PL/SQL):**
   - Create normalized tables with `PRIMARY KEY`, `FOREIGN KEY`, and `CHECK` constraints.
   - Insert all 50 cleaned student records.
   - Run the PL/SQL procedure `calculate_student_grades` to populate grades and pass/fail/absent results.
4. **Visualization & Reporting (Matplotlib + Power BI):**
   - Generate 4 static analytical charts using Matplotlib (`outputs/`).
   - Configure the interactive Power BI dashboard using `data/cleaned_student_data.csv`, `powerbi/DAX_Measures.dax`, and `powerbi/green_white_theme.json`.
5. **Testing & Validation:**
   - Hand-verify 20 student records, absent students, `< 75%` attendance flags, tied rankings, and Python-vs-SQL consistency.

---

## 4. Technology Used
- **Python 3:** `Pandas` (data loading, merging, cleaning, aggregation), `NumPy` (numerical calculations), `Matplotlib` (charts), `Jupyter Notebook` (step-by-step interactive analysis).
- **Oracle SQL & PL/SQL:** Relational schema (`CREATE TABLE`), data loading (`INSERT`), analytical queries (`JOIN`, `GROUP BY`, `RANK() OVER`), and PL/SQL stored procedure (`CURSOR`, `IF-ELSIF-ELSE`).
- **Microsoft Power BI:** Data modeling, DAX measures, KPI cards, interactive charts, slicers, and custom JSON theme.

---

## 5. Dataset Description
| File | Description |
|---|---|
| `data/raw_marks.csv` | 52 rows (50 students + 2 duplicates), 8 columns (`Student_ID`, `Student_Name`, `Department`, `Semester`, `Subject`, `Internal_Marks`, `External_Marks`, `Exam_Status`), with 2 missing values and 3 absent students. |
| `data/raw_attendance.csv` | 51 rows (50 students + 1 duplicate), 4 columns (`Student_ID`, `Total_Classes`, `Classes_Attended`, `Attendance`), with 2 missing values and 11 students below 75%. |
| `data/cleaned_student_data.csv` | 50 cleaned and merged student records with 15 columns including `Total_Marks`, `Percentage`, `Grade`, `Result`, `Attendance_Status`, and `Rank`. |

### Grading Scale
| Percentage / Condition | Grade | Result |
|---|---|---|
| `Exam_Status = 'Absent'` | `AB` | `Absent` |
| `>= 90` | `A+` | `Pass` |
| `80 – 89` | `A` | `Pass` |
| `70 – 79` | `B` | `Pass` |
| `60 – 69` | `C` | `Pass` |
| `50 – 59` | `D` | `Pass` |
| `< 50` (Present) | `F` | `Fail` |

---

## 6. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    STUDENTS ||--o{ MARKS : "scores"
    STUDENTS ||--o{ ATTENDANCE : "maintains"

    STUDENTS {
        VARCHAR2 student_id PK
        VARCHAR2 student_name
        VARCHAR2 department
        VARCHAR2 semester
    }

    MARKS {
        NUMBER mark_id PK
        VARCHAR2 student_id FK
        VARCHAR2 subject
        NUMBER internal_marks
        NUMBER external_marks
        NUMBER total_marks
        NUMBER percentage
        VARCHAR2 exam_status
        VARCHAR2 grade
        VARCHAR2 result
    }

    ATTENDANCE {
        NUMBER attendance_id PK
        VARCHAR2 student_id FK
        NUMBER total_classes
        NUMBER classes_attended
        NUMBER attendance_pct
    }
```

---

## 7. Visual Outputs (Charts)

### Grade Distribution
![Grade Distribution](../outputs/grade_distribution.png)

### Subject-wise Average Marks
![Subject-wise Average Marks](../outputs/subject_wise_average.png)

### Top 10 Performing Students
![Top 10 Performing Students](../outputs/top_10_students.png)

### Attendance Distribution
![Attendance Distribution](../outputs/attendance_distribution.png)

> **Power BI Dashboard Screenshot:** Follow [PowerBI_Setup_Guide.md](../powerbi/PowerBI_Setup_Guide.md) in Power BI Desktop to generate the interactive `.pbix` report and capture a dashboard screenshot here.

---

## 8. Results and Conclusion
From the analysis of 50 B.Tech 2nd-year students:
- **Average Total Marks:** `71.50 / 100`
- **Overall Pass Percentage:** `86.0%` (`43` passed, `4` failed, `3` absent)
- **Average Attendance:** `80.42%`
- **Toppers (`A+`, `>= 90%`):** `9` students, led by **Aarav Sharma (`ABES101`)** with `97` marks.
- **Low Attendance (`< 75%`):** `11` students flagged for attendance counseling (note: all 3 absent students and all 4 failing students also had attendance `< 75%`, showing a clear link between low attendance and poor academic outcomes).
- **Best Performing Subject:** `DBMS` (`75.70` average), followed by `Python Programming` (`74.20`).
- **Lowest Performing Subject:** `Computer Networks` (`67.90` average).

**Conclusion:** The project successfully demonstrates how raw academic CSV data can be cleaned in Python, structured and processed in Oracle SQL/PLSQL, and turned into actionable insights for faculty and college administrators.

---

## 9. Future Scope
1. **Multi-Subject Per Student:** Extend the dataset so each student has marks across all 5 subjects rather than 1 primary subject row.
2. **Automated Oracle Ingestion:** Load cleaned CSV files directly into Oracle using SQL*Loader or Python `oracledb`.
3. **Semester-over-Semester Comparison:** Track student progress across 1st, 2nd, 3rd, and 4th years to detect early dropout or backlog risks.
4. **Automated Email Alerts:** Send attendance warning summaries when a student's attendance drops below 75%.
