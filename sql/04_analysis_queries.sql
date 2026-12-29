-- ============================================================================
-- 04_analysis_queries.sql
-- Oracle SQL Queries for Student Performance and Attendance Analysis
-- ============================================================================

-- 1. Basic SELECT Queries
SELECT * FROM STUDENTS ORDER BY student_id;
SELECT * FROM MARKS ORDER BY student_id;
SELECT * FROM ATTENDANCE ORDER BY student_id;

-- 2. Student-Wise Complete Results (JOIN across all 3 tables)
SELECT
    s.student_id,
    s.student_name,
    s.department,
    s.semester,
    m.subject,
    m.internal_marks,
    m.external_marks,
    m.total_marks,
    m.percentage,
    m.exam_status,
    m.grade,
    m.result,
    a.attendance_pct
FROM STUDENTS s
JOIN MARKS m ON s.student_id = m.student_id
JOIN ATTENDANCE a ON s.student_id = a.student_id
ORDER BY s.student_id;

-- 3. Topper Identification (Top 10 with RANK for tied marks)
SELECT * FROM (
    SELECT
        RANK() OVER (ORDER BY m.total_marks DESC) AS student_rank,
        s.student_id,
        s.student_name,
        s.department,
        m.subject,
        m.total_marks,
        m.grade
    FROM STUDENTS s
    JOIN MARKS m ON s.student_id = m.student_id
    WHERE m.exam_status = 'Present'
)
WHERE student_rank <= 10
ORDER BY student_rank, student_id;

-- 4. All A+ Toppers (Percentage >= 90)
SELECT
    s.student_id,
    s.student_name,
    s.department,
    m.subject,
    m.total_marks,
    m.grade
FROM STUDENTS s
JOIN MARKS m ON s.student_id = m.student_id
WHERE m.percentage >= 90 AND m.exam_status = 'Present'
ORDER BY m.total_marks DESC, s.student_id;

-- 5. Low Attendance Student List (Attendance < 75%)
SELECT
    s.student_id,
    s.student_name,
    s.department,
    a.attendance_pct,
    m.total_marks,
    m.result
FROM STUDENTS s
JOIN ATTENDANCE a ON s.student_id = a.student_id
JOIN MARKS m ON s.student_id = m.student_id
WHERE a.attendance_pct < 75
ORDER BY a.attendance_pct ASC, s.student_id;

-- 6. Absent Students List
SELECT
    s.student_id,
    s.student_name,
    s.department,
    m.subject,
    m.internal_marks,
    m.external_marks,
    m.grade,
    m.result
FROM STUDENTS s
JOIN MARKS m ON s.student_id = m.student_id
WHERE m.exam_status = 'Absent'
ORDER BY s.student_id;

-- 7. Overall KPI Summary and Pass Percentage Calculation
SELECT
    COUNT(*) AS total_students,
    ROUND(AVG(m.total_marks), 2) AS average_marks,
    SUM(CASE WHEN m.result = 'Pass' THEN 1 ELSE 0 END) AS passed_students,
    ROUND(SUM(CASE WHEN m.result = 'Pass' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS pass_percentage,
    ROUND(AVG(a.attendance_pct), 2) AS average_attendance,
    SUM(CASE WHEN m.percentage >= 90 AND m.exam_status = 'Present' THEN 1 ELSE 0 END) AS topper_count,
    SUM(CASE WHEN a.attendance_pct < 75 THEN 1 ELSE 0 END) AS low_attendance_students
FROM MARKS m
JOIN ATTENDANCE a ON m.student_id = a.student_id;

-- 8. Subject-wise Average Marks
SELECT
    m.subject,
    COUNT(*) AS total_students,
    ROUND(AVG(m.total_marks), 2) AS avg_marks,
    ROUND(AVG(a.attendance_pct), 2) AS avg_attendance
FROM MARKS m
JOIN ATTENDANCE a ON m.student_id = a.student_id
GROUP BY m.subject
ORDER BY avg_marks DESC;

-- 9. Grade Distribution
SELECT
    grade,
    COUNT(*) AS student_count
FROM MARKS
GROUP BY grade
ORDER BY student_count DESC;
