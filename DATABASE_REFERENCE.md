"""
Smart Attendance System - Database Reference Guide
================================================================================

This document provides SQL queries and database operations reference.
"""

# ============================================================================
# 1. DATABASE INITIALIZATION
# ============================================================================

"""
Automatic: Called on app startup via init_db()

Tables created:

1. STUDENTS TABLE:
   - Stores student information
   - roll_no is UNIQUE key for lookups
   - Foreign key in attendance table

2. ATTENDANCE TABLE:
   - Stores attendance records
   - Links to students via roll_no (foreign key)
   - date is in YYYY-MM-DD format
   - time is in HH:MM:SS format
   - status can be "Present" or "Absent"
"""

# ============================================================================
# 2. COMMON SQL QUERIES
# ============================================================================

# ---- Student Operations ----

# Add a student
INSERT INTO students (roll_no, name, father_name, mother_name, photo_path)
VALUES ('001', 'Raj Kumar', 'Ramesh Kumar', 'Priya Devi', 'photo_001.jpg');

# Get all students
SELECT * FROM students ORDER BY roll_no;

# Get single student
SELECT * FROM students WHERE roll_no = '001';

# Update student
UPDATE students 
SET name = 'New Name', photo_path = 'new_photo.jpg'
WHERE roll_no = '001';

# Delete student
DELETE FROM students WHERE roll_no = '001';

# Count students
SELECT COUNT(*) as total_students FROM students;


# ---- Attendance Operations ----

# Mark attendance
INSERT INTO attendance (roll_no, date, time, status)
VALUES ('001', '2024-03-27', '09:30:00', 'Present');

# Get attendance for a date
SELECT a.roll_no, s.name, a.date, a.time, a.status
FROM attendance a
JOIN students s ON a.roll_no = s.roll_no
WHERE a.date = '2024-03-27'
ORDER BY a.roll_no;

# Get attendance for a student
SELECT * FROM attendance
WHERE roll_no = '001'
ORDER BY date DESC;

# Get today's attendance (with student names)
SELECT a.roll_no, s.name, a.time, a.status
FROM attendance a
JOIN students s ON a.roll_no = s.roll_no
WHERE a.date = DATE('now')
ORDER BY a.roll_no;

# Get students marked present today
SELECT DISTINCT roll_no
FROM attendance
WHERE date = DATE('now') AND status = 'Present';

# Get students NOT marked today (absent)
SELECT s.roll_no, s.name
FROM students s
WHERE s.roll_no NOT IN (
    SELECT roll_no FROM attendance WHERE date = DATE('now')
)
ORDER BY s.roll_no;


# ---- Monthly Report Queries ----

# Monthly statistics for one student
SELECT 
    s.roll_no,
    s.name,
    COUNT(CASE WHEN a.status = 'Present' THEN 1 END) as present_days,
    COUNT(CASE WHEN a.status = 'Absent' THEN 1 END) as absent_days,
    COUNT(*) as total_days,
    ROUND(
        COUNT(CASE WHEN a.status = 'Present' THEN 1 END) * 100.0 / COUNT(*),
        1
    ) as attendance_percentage
FROM students s
LEFT JOIN attendance a ON s.roll_no = a.roll_no
    AND a.date LIKE '2024-03%'  -- March 2024
WHERE s.roll_no = '001'
GROUP BY s.roll_no;

# Monthly statistics for all students
SELECT 
    s.roll_no,
    s.name,
    COUNT(CASE WHEN a.status = 'Present' THEN 1 END) as present_days,
    COUNT(CASE WHEN a.status = 'Absent' THEN 1 END) as absent_days,
    COUNT(*) as total_days,
    ROUND(
        COUNT(CASE WHEN a.status = 'Present' THEN 1 END) * 100.0 / COUNT(*),
        1
    ) as attendance_percentage
FROM students s
LEFT JOIN attendance a ON s.roll_no = a.roll_no
    AND a.date LIKE '2024-03%'  -- March 2024
GROUP BY s.roll_no
ORDER BY s.roll_no;

# Detailed records for a student in a month
SELECT date, status
FROM attendance
WHERE roll_no = '001' AND date LIKE '2024-03%'
ORDER BY date;


# ============================================================================
# 3. PYTHON FUNCTIONS REFERENCE
# ============================================================================

"""
Core Database Functions Available in app.py:

1. INITIALIZATION:
   - init_db()
     Creates tables on startup
     Called automatically

2. STUDENT FUNCTIONS:
   - add_student_db(roll_no, name, father_name, mother_name, photo_path)
     Returns: (success: bool, message: str)
     
   - get_all_students()
     Returns: List of dicts with all students
     
   - get_student_by_roll(roll_no)
     Returns: Dict with student data or None
     
   - delete_student_db(roll_no)
     Returns: (success: bool, message: str)

3. ATTENDANCE FUNCTIONS:
   - mark_attendance_db(roll_no, status="Present")
     Returns: (success: bool, message: str)
     Records timestamp automatically
     
   - get_attendance_by_date(attendance_date)
     Returns: List of dicts with all records for date
     Date format: "YYYY-MM-DD"
     
   - get_attendance_by_roll(roll_no)
     Returns: List of dicts with all records for student
     
   - get_today_attendance_db()
     Returns: List of dicts with today's records
     
   - get_marked_students_today()
     Returns: List of roll_no strings marked present today

4. REPORT FUNCTIONS:
   - get_monthly_attendance_report(roll_no, year, month)
     Returns: Dict with:
       - student: student info
       - records: list of attendance records
       - present_days: count (int)
       - absent_days: count (int)
       - total_days: count (int)
       - attendance_percentage: float (0-100)
       - eligibility: str ("Eligible" or "Below XX.X%")
     
   - get_all_monthly_report(year, month)
     Returns: List of report dicts for all students
"""

# ============================================================================
# 4. DATABASE SCHEMA DETAILS
# ============================================================================

"""
STUDENTS TABLE:
┌────────────┬────────────┬──────┬─────────────────────────┐
│ Column     │ Type       │ Key  │ Description             │
├────────────┼────────────┼──────┼─────────────────────────┤
│ id         │ INTEGER    │ PK   │ Auto-increment ID       │
│ roll_no    │ TEXT       │ UNQ  │ Unique roll number      │
│ name       │ TEXT       │      │ Student name            │
│ father_name│ TEXT       │      │ Father's name           │
│ mother_name│ TEXT       │      │ Mother's name           │
│ photo_path │ TEXT       │      │ Path to photo file      │
└────────────┴────────────┴──────┴─────────────────────────┘

ATTENDANCE TABLE:
┌────────┬────────┬──────┬──────────────────────────┐
│ Column │ Type   │ Key  │ Description              │
├────────┼────────┼──────┼──────────────────────────┤
│ id     │ INTEGER│ PK   │ Auto-increment ID        │
│ roll_no│ TEXT   │ FK   │ Links to students.roll_no│
│ date   │ TEXT   │      │ Date (YYYY-MM-DD)        │
│ time   │ TEXT   │      │ Time (HH:MM:SS)          │
│ status │ TEXT   │      │ "Present" or "Absent"    │
└────────┴────────┴──────┴──────────────────────────┘

Constraints:
- students.roll_no: UNIQUE (no duplicates)
- attendance.roll_no: FOREIGN KEY → students.roll_no
"""

# ============================================================================
# 5. ATTENDANCE PERCENTAGE CALCULATION
# ============================================================================

"""
Formula Used in Monthly Reports:

attendance_percentage = (present_days / total_days) * 100

Where:
- present_days = Count of records with status = 'Present'
- absent_days = Count of records with status = 'Absent'
- total_days = present_days + absent_days

Eligibility:
- If attendance_percentage >= 75: "Eligible"
- Else: "Below {attendance_percentage:.1f}%"

Example Calculation:
Roll 001, March 2024:
- Present days: 18
- Absent days: 2
- Total days: 20
- Percentage: (18 / 20) × 100 = 90.0%
- Status: "Eligible" ✓

Roll 002, March 2024:
- Present days: 14
- Absent days: 6
- Total days: 20
- Percentage: (14 / 20) × 100 = 70.0%
- Status: "Below 70.0%" ✗
"""

# ============================================================================
# 6. DATA FLOW EXAMPLES
# ============================================================================

"""
SCENARIO 1: Adding a Student
1. User submits form with details
2. Flask route /add called with POST data
3. add_student_db() called
4. INSERT query executed
5. If roll_no already exists: IntegrityError caught
6. Return success/error message
7. Redirect to students list

SCENARIO 2: Marking Attendance
1. User selects student and clicks "Mark Present"
2. Flask route /attendance POST called
3. mark_attendance_db(roll_no, "Present") called
4. Check if already marked today (optional)
5. INSERT into attendance table
   - roll_no: from form
   - date: today (DATE('now'))
   - time: now (TIME('now'))
   - status: "Present"
6. Return success message
7. Page refreshes, shows updated attendance list

SCENARIO 3: Generating Monthly Report
1. User selects month/year on report page
2. Flask route /monthly_report GET called
3. If single student selected:
   - get_monthly_attendance_report(roll_no, year, month)
4. Else:
   - get_all_monthly_report(year, month)
5. For each student:
   - Query attendance records for date range
   - Calculate statistics
   - Determine eligibility
6. Return data to template
7. Template renders report with tables/charts

SCENARIO 4: Using Auto-Detection
1. User uploads photo or captures from camera
2. JavaScript sends base64 image to /auto_detect_face
3. Flask endpoint receives JSON request
4. Image saved temporarily
5. detect_and_match_faces() processes image
6. If match found with confidence > threshold:
   - mark_attendance_db() called automatically
   - Return success JSON with student info
7. Else:
   - Return error JSON with "no match" message
8. Client displays result to user
"""

# ============================================================================
# 7. USEFUL QUERIES FOR REPORTING
# ============================================================================

"""
Get all students with their attendance status today:
"""
SELECT 
    s.roll_no,
    s.name,
    CASE 
        WHEN a.status = 'Present' THEN 'Present'
        WHEN a.status = 'Absent' THEN 'Absent'
        ELSE 'Not Marked'
    END as today_status
FROM students s
LEFT JOIN attendance a ON s.roll_no = a.roll_no AND a.date = DATE('now')
ORDER BY s.roll_no;


"""
Get attendance summary for last 7 days:
"""
SELECT 
    s.roll_no,
    s.name,
    COUNT(CASE WHEN a.status = 'Present' THEN 1 END) as present_count,
    COUNT(CASE WHEN a.status = 'Absent' THEN 1 END) as absent_count
FROM students s
LEFT JOIN attendance a ON s.roll_no = a.roll_no 
    AND a.date >= DATE('now', '-7 days')
GROUP BY s.roll_no
ORDER BY s.roll_no;


"""
Find students with low attendance (below 60%):
"""
SELECT 
    s.roll_no,
    s.name,
    COUNT(CASE WHEN a.status = 'Present' THEN 1 END) as present,
    COUNT(*) as total,
    ROUND(COUNT(CASE WHEN a.status = 'Present' THEN 1 END) * 100.0 / COUNT(*), 1) as percentage
FROM students s
LEFT JOIN attendance a ON s.roll_no = a.roll_no 
    AND a.date LIKE '2024-03%'
GROUP BY s.roll_no
HAVING percentage < 60
ORDER BY percentage;


"""
Get attendance trends (week by week):
"""
SELECT 
    STRFTIME('%W', a.date) as week_number,
    COUNT(CASE WHEN a.status = 'Present' THEN 1 END) as presents,
    COUNT(CASE WHEN a.status = 'Absent' THEN 1 END) as absents,
    COUNT(*) as total
FROM attendance a
WHERE a.date LIKE '2024-03%'
GROUP BY week_number
ORDER BY week_number;

# ============================================================================
# 8. BACKUP & MAINTENANCE
# ============================================================================

"""
BACKUP:
1. Copy database.db to backup location
2. Schedule automatic backups (e.g., daily)
3. Keep at least 3 versions (for rollback)

MAINTENANCE:
1. Regularly check database size
2. Archive old attendance records (yearly)
3. Validate data integrity
4. Check for orphaned records

OPTIMIZATION:
1. Add indexes on frequently queried columns:
   CREATE INDEX idx_attendance_date ON attendance(date);
   CREATE INDEX idx_attendance_rollno ON attendance(roll_no);
   
2. Analyze query performance:
   EXPLAIN QUERY PLAN SELECT ... FROM ...
   
3. VACUUM to optimize database file:
   VACUUM;
"""

# ============================================================================
# 9. ERROR HANDLING
# ============================================================================

"""
Common Errors & Solutions:

Error: database is locked
Cause: Multiple connections writing simultaneously
Solution: Use proper connection context manager (already done)

Error: UNIQUE constraint failed: students.roll_no
Cause: Duplicate roll number inserted
Solution: Caught in add_student_db() - returns error message

Error: FOREIGN KEY constraint failed
Cause: Trying to reference non-existent student
Solution: Validate roll_no exists before inserting attendance

Error: no such table: students
Cause: Database not initialized
Solution: Call init_db() or run app.py (auto-initializes)
"""

# ============================================================================
# 10. SQLITE FEATURES USED
# ============================================================================

"""
SQLite Features Leveraged:

1. AUTOINCREMENT:
   - Auto-generate unique IDs
   - Used for both tables

2. UNIQUE CONSTRAINT:
   - Prevent duplicate roll numbers
   - Enforced at database level

3. FOREIGN KEY:
   - Link attendance to students
   - Referential integrity

4. TEXT TYPE for Dates/Times:
   - Flexible date format (YYYY-MM-DD)
   - Flexible time format (HH:MM:SS)
   - Easy sorting and comparison

5. ROW FACTORY:
   - Return rows as dict-like objects
   - Easy access: row['column_name']

6. CONTEXT MANAGER:
   - with get_db() as conn:
   - Auto-commits on successful completion
   - Auto-rollback on exception

7. TRANSACTIONS:
   - conn.execute() multiple statements
   - conn.commit() all at once
   - Ensures data consistency
"""

# ============================================================================
# END OF DATABASE REFERENCE
# ============================================================================
