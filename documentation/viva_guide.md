# Viva Preparation Guide (Q&A)
**Project:** Student Performance and Attendance Dashboard

Use these short, clear answers to explain your project confidently during your B.Tech 2nd Year viva.

---

### 1. What is the goal of your project?
Our project combines separate student marks and attendance files, cleans data errors (missing values and duplicates), calculates grades and pass/fail status in Python and Oracle PL/SQL, and presents key academic KPIs (like Pass %, Toppers, and Low Attendance alerts) in a Power BI dashboard.

### 2. Why did you use Python if you also used Oracle SQL?
- **Python (Pandas, NumPy, Matplotlib)** is best for **data cleaning** (handling `NaN` values and duplicate rows from raw CSVs) and quick exploratory charts.
- **Oracle SQL & PL/SQL** is best for **structured database storage** (with Primary/Foreign Keys) and **business rule automation** using stored procedures.
- **Power BI** is best for **interactive management dashboards** with slicers and DAX KPIs.

### 3. How did you handle missing values and duplicates?
- We checked duplicates using `duplicated(subset=['Student_ID'])` and removed them with `drop_duplicates(subset=['Student_ID'], keep='first')`.
- For missing numeric marks/attendance, we filled (`fillna`) using the **rounded median** of valid records instead of deleting the student's entire row, because median is not skewed by extreme outliers.

### 4. How did you handle Absent students?
In both Python and the Oracle PL/SQL procedure `calculate_student_grades`, we check `Exam_Status = 'Absent'` **before** checking percentage ranges. Even if an absent student has internal marks, they are assigned **Grade = `AB`** and **Result = `Absent`** so they are never mistakenly marked as Pass or normal Fail.

### 5. How did you handle tied marks in rankings?
- In Python: `df['Total_Marks'].rank(method='min', ascending=False)`
- In Oracle SQL: `RANK() OVER (ORDER BY m.total_marks DESC)`
Both give tied students the exact same rank (for example, `ABES103` and `ABES124` both scored `94` and both get **Rank 4**, and the next student gets **Rank 6**).

### 6. Why did you create 3 tables (`STUDENTS`, `MARKS`, `ATTENDANCE`) in Oracle?
Splitting data into 3 tables reduces redundancy (normalization). `STUDENTS` stores student profile info once (`student_id` is the Primary Key), while `MARKS` and `ATTENDANCE` reference `STUDENTS(student_id)` via Foreign Keys to maintain referential integrity.

### 7. What is a PL/SQL Cursor and why did you use one?
A cursor (`CURSOR c_marks`) lets our PL/SQL procedure iterate row-by-row over the `MARKS` table, apply the `IF-ELSIF-ELSE` grading criteria, handle absent students, and `UPDATE` each row's `total_marks`, `percentage`, `grade`, and `result`.

### 8. What are DAX measures in Power BI?
DAX (Data Analysis Expressions) measures are dynamic formulas like `Pass Percentage = DIVIDE(...)` that recalculate automatically whenever the user clicks a slicer (`Department`, `Subject`, or `Semester`).

### 9. What insight did you discover from the data?
Out of 50 students, 11 had attendance below 75%, and all 3 absent students plus all 4 failing students came from that low-attendance group — clearly highlighting the strong link between regular attendance and passing marks.
