-- ============================================================================
-- 01_create_tables.sql
-- Student Performance and Attendance Dashboard (Oracle SQL)
-- Creates 3 normalized tables: STUDENTS, MARKS, ATTENDANCE
-- ============================================================================

-- Optional cleanup if re-running the script
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE ATTENDANCE CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN NULL;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE MARKS CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN NULL;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE STUDENTS CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN NULL;
END;
/

-- 1. STUDENTS table (Master table)
CREATE TABLE STUDENTS (
    student_id   VARCHAR2(10)  PRIMARY KEY,
    student_name VARCHAR2(100) NOT NULL,
    department   VARCHAR2(20)  NOT NULL,
    semester     VARCHAR2(10)  NOT NULL
);

-- 2. MARKS table (References STUDENTS)
CREATE TABLE MARKS (
    mark_id        NUMBER(5)     PRIMARY KEY,
    student_id     VARCHAR2(10)  NOT NULL,
    subject        VARCHAR2(50)  NOT NULL,
    internal_marks NUMBER(5,2)   NOT NULL CHECK (internal_marks BETWEEN 0 AND 30),
    external_marks NUMBER(5,2)   NOT NULL CHECK (external_marks BETWEEN 0 AND 70),
    total_marks    NUMBER(5,2),
    percentage     NUMBER(5,2),
    exam_status    VARCHAR2(10)  NOT NULL CHECK (exam_status IN ('Present', 'Absent')),
    grade          VARCHAR2(5),
    result         VARCHAR2(10),
    CONSTRAINT fk_marks_student FOREIGN KEY (student_id) REFERENCES STUDENTS(student_id)
);

-- 3. ATTENDANCE table (References STUDENTS)
CREATE TABLE ATTENDANCE (
    attendance_id    NUMBER(5)    PRIMARY KEY,
    student_id       VARCHAR2(10) NOT NULL,
    total_classes    NUMBER(4)    NOT NULL CHECK (total_classes > 0),
    classes_attended NUMBER(4)    NOT NULL CHECK (classes_attended >= 0),
    attendance_pct   NUMBER(5,2)  NOT NULL CHECK (attendance_pct BETWEEN 0 AND 100),
    CONSTRAINT fk_att_student FOREIGN KEY (student_id) REFERENCES STUDENTS(student_id)
);
