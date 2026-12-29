-- ============================================================================
-- 03_plsql_grade_procedure.sql
-- Oracle PL/SQL Procedure to calculate Total Marks, Percentage, Grade & Result
-- ============================================================================

SET SERVEROUTPUT ON;

CREATE OR REPLACE PROCEDURE calculate_student_grades IS
    CURSOR c_marks IS
        SELECT mark_id, student_id, internal_marks, external_marks, exam_status
        FROM MARKS;

    v_total  NUMBER(5,2);
    v_pct    NUMBER(5,2);
    v_grade  VARCHAR2(5);
    v_result VARCHAR2(10);
    v_count  NUMBER := 0;
BEGIN
    FOR rec IN c_marks LOOP
        v_total := rec.internal_marks + rec.external_marks;
        v_pct   := ROUND((v_total / 100) * 100, 2);

        -- Handle absent students first
        IF UPPER(TRIM(rec.exam_status)) = 'ABSENT' THEN
            v_grade  := 'AB';
            v_result := 'Absent';
        ELSIF v_pct >= 90 THEN
            v_grade  := 'A+';
            v_result := 'Pass';
        ELSIF v_pct >= 80 THEN
            v_grade  := 'A';
            v_result := 'Pass';
        ELSIF v_pct >= 70 THEN
            v_grade  := 'B';
            v_result := 'Pass';
        ELSIF v_pct >= 60 THEN
            v_grade  := 'C';
            v_result := 'Pass';
        ELSIF v_pct >= 50 THEN
            v_grade  := 'D';
            v_result := 'Pass';
        ELSE
            v_grade  := 'F';
            v_result := 'Fail';
        END IF;

        UPDATE MARKS
        SET total_marks = v_total,
            percentage  = v_pct,
            grade       = v_grade,
            result      = v_result
        WHERE mark_id = rec.mark_id;

        v_count := v_count + 1;
    END LOOP;

    COMMIT;
    DBMS_OUTPUT.PUT_LINE('Successfully graded ' || v_count || ' student records.');
END calculate_student_grades;
/

-- Execute the procedure
EXEC calculate_student_grades;
