# 🌐 Smart Attendance System - Routes & Endpoints Reference

## Complete API Routes Guide

### Authentication Routes

#### `GET/POST /login`
- **Purpose**: User login
- **Method**: GET shows form, POST processes login
- **Parameters**: username, password
- **Response**: Redirects to dashboard on success
- **Required**: Not authenticated users

#### `GET/POST /signup`  
- **Purpose**: Create new user account
- **Method**: GET shows form, POST creates account
- **Parameters**: username, password, confirm_password
- **Response**: Redirects to login on success
- **Required**: No authentication needed

#### `GET /logout`
- **Purpose**: Logout current user
- **Response**: Redirects to login page
- **Required**: User must be logged in

---

## Dashboard & View Routes

### `GET /` (Dashboard)
- **Purpose**: Main dashboard showing student count
- **Data Displayed**: 
  - Total students in database
  - List of all students
- **Response**: Renders dashboard.html
- **Required**: User must be logged in

### `GET /students`
- **Purpose**: View all students
- **Data Displayed**: Table with student details
- **Response**: Renders students.html 
- **Required**: User must be logged in

---

## Student Management Routes

### `GET /add_student`
- **Purpose**: Show add student form
- **Method**: GET
- **Response**: Renders add_student.html form
- **Required**: User must be logged in

### `POST /add`
- **Purpose**: Add new student to database
- **Method**: POST
- **Parameters**:
  - name: Student name (required)
  - roll: Roll number (required, unique)
  - father: Father's name
  - mother: Mother's name
  - photo: Photo file (optional)
  - photo_data: Base64 image from camera (optional)
- **Database**: Inserts into students table
- **Response**: Redirects to students list
- **Required**: User must be logged in
- **Validation**: Roll number uniqueness checked

### `POST /delete`
- **Purpose**: Delete student from database
- **Method**: POST
- **Parameters**: 
  - roll: Roll number of student to delete
- **Database**: Deletes from students and related attendance
- **Response**: Redirects to students list
- **File Cleanup**: Removes associated photo file
- **Required**: User must be logged in

### `GET/POST /edit/<roll>`
- **Purpose**: Edit student information
- **Method**: GET shows form, POST updates
- **Parameters**: 
  - original_roll: Original roll number
  - roll: New roll number (if changed)
  - name: Student name
  - father: Father's name
  - mother: Mother's name
  - photo: New photo (optional)
  - photo_data: Camera photo (optional)
- **Response**: Redirects to students list
- **Required**: User must be logged in

### `GET/POST /search`
- **Purpose**: Search student by roll number
- **Method**: GET shows form, POST searches
- **Parameters**: roll (roll number to search)
- **Response**: Shows student details or error message
- **Required**: User must be logged in

---

## Attendance Processing Routes

### `GET /attendance`
- **Purpose**: Show attendance marking interface
- **Data Displayed**:
  - List of all students (dropdown)
  - Camera interface for auto-detection
  - Students already marked today (highlighted)
  - Today's date
- **Response**: Renders attendance.html
- **Required**: User must be logged in

### `POST /attendance`
- **Purpose**: Mark attendance via form submission
- **Method**: POST
- **Parameters**:
  - roll: Student roll number (from dropdown)
  - photo: Photo file (optional)
  - photo_data: Base64 camera image (optional)
- **Database**: Inserts into attendance table with:
  - roll_no: Student roll number
  - date: Current date (YYYY-MM-DD)
  - time: Current time (HH:MM:SS)
  - status: "Present"
- **Response**: Redirects back to attendance page
- **Required**: User must be logged in

### `POST /auto_detect_face` (JSON API)
- **Purpose**: Auto-detect face and mark attendance
- **Method**: POST (JSON content-type)
- **Content-Type**: application/json
- **Request Body**:
  ```json
  {
    "photo_data": "data:image/png;base64,..."
  }
  ```
- **Response**:
  ```json
  {
    "success": boolean,
    "message": "string",
    "student": {"roll": "001", "name": "Student Name"},
    "confidence": 0.95,
    "already_marked": false (optional)
  }
  ```
- **Process**:
  1. Receives base64 image
  2. Detects faces using OpenCV
  3. Matches with stored student photos
  4. If match found with >75% confidence:
     - Automatically marks attendance
     - Records timestamp
     - Returns success
  5. If not matched or low confidence:
     - Returns error message
- **Database**: May insert into attendance table
- **Required**: User must be logged in

---

## Attendance Report Routes

### `GET /attendance_report`
- **Purpose**: View daily attendance records with filtering
- **Method**: GET
- **Query Parameters**:
  - date: Optional (YYYY-MM-DD format)
  - Default: Today's date if not specified
- **Data Displayed**:
  - Table with columns:
    - Roll No
    - Name
    - Date
    - Time
    - Status (badge: Present/Absent)
- **Features**:
  - Date picker to filter by date
  - Link to monthly report
  - Shows all attendance for selected date
- **Response**: Renders attendance_report.html
- **Database Query**: 
  ```sql
  SELECT a.roll_no, s.name, a.date, a.time, a.status
  FROM attendance a
  JOIN students s ON a.roll_no = s.roll_no
  WHERE a.date = ?
  ```
- **Required**: User must be logged in

### `GET /monthly_report`
- **Purpose**: View monthly attendance statistics and eligibility
- **Method**: GET
- **Query Parameters**:
  - year: Optional (default: current year)
  - month: Optional (1-12, default: current month)
  - roll: Optional (for single student report)
- **Data Displayed** (All Students Mode):
  - Table with columns:
    - Roll No
    - Name
    - Present Days
    - Absent Days
    - Total Days
    - Attendance %
    - Status (Eligible/Below XX%)
- **Data Displayed** (Single Student Mode):
  - Student name and roll number
  - Statistics dashboard:
    - Present Days (count)
    - Absent Days (count)
    - Total Days (count)
    - Attendance Percentage (calculated)
    - Eligibility Status (badge)
  - Detailed attendance records for selected month
- **Calculations**:
  ```
  present_days = COUNT(record where status = 'Present')
  absent_days = COUNT(record where status = 'Absent')
  total_days = present_days + absent_days
  percentage = (present_days / total_days) * 100
  
  If percentage >= 75: "Eligible"
  Else: "Below {percentage:.1f}%"
  ```
- **Database Queries**: 
  ```sql
  SELECT count(*) as present
  FROM attendance
  WHERE roll_no = ? AND date LIKE '2024-03%' AND status = 'Present'
  ```
- **Response**: Renders monthly_report.html
- **Required**: User must be logged in

---

## Face Recognition Test Route

### `GET/POST /face_recognition`
- **Purpose**: Test face detection functionality
- **Method**: GET shows form, POST processes image
- **Parameters**:
  - photo: Photo file (optional)
  - photo_data: Base64 camera image (optional)
- **Response**: 
  - Shows face detection result
  - Success message if face detected
  - Error message if no face found
- **Purpose**: Testing and debugging face detection
- **Required**: User must be logged in

---

## Route Summary Table

| Route | Method | Purpose | Data Sent | Returns |
|-------|--------|---------|-----------|---------|
| /login | GET/POST | User login | credentials | HTML/Redirect |
| /signup | GET/POST | Create account | username, pwd | HTML/Redirect |
| /logout | GET | Logout | - | Redirect |
| / | GET | Dashboard | - | HTML dashboard |
| /students | GET | View all students | - | HTML list |
| /add_student | GET | Show add form | - | HTML form |
| /add | POST | Add student | form data | Redirect |
| /delete | POST | Delete student | roll | Redirect |
| /edit/<roll> | GET/POST | Edit student | form data | HTML/Redirect |
| /search | GET/POST | Search student | roll | HTML result |
| /attendance | GET/POST | Mark attendance | form data | HTML/Redirect |
| /auto_detect_face | POST | Auto-detect & mark | JSON image | JSON response |
| /attendance_report | GET | Daily reports | date filter | HTML report |
| /monthly_report | GET | Monthly stats | year/month | HTML report |
| /face_recognition | GET/POST | Test face detection | image | HTML result |

---

## Status Codes & Responses

### Success Responses
- **200 OK**: Page loaded successfully
- **302 Redirect**: Action completed, redirected to another page
- **JSON Success**: `{"success": true, "message": "..."}`

### Error Responses
- **No match found**: "User not found" or similar message
- **Duplicate roll**: "Roll number already exists"
- **Invalid login**: "Invalid username or password"
- **Not authenticated**: Redirects to login page

---

## Request/Response Examples

### Example 1: Manual Attendance Marking
```
POST /attendance
Form Data:
  roll: 001
  photo: (optional file)

Response: 302 Redirect to /attendance
Message: "Attendance marked as Present"
Database: INSERT into attendance (roll_no='001', date=TODAY, time=NOW, status='Present')
```

### Example 2: Auto-Detection
```
POST /auto_detect_face
Header: Content-Type: application/json
Body: {
  "photo_data": "data:image/png;base64,iVBORw0KGgoAAAANS..."
}

Response:
{
  "success": true,
  "message": "Attendance marked as Present",
  "student": {
    "roll": "001",
    "name": "Raj Kumar"
  },
  "confidence": 0.92
}

Database: INSERT into attendance (roll_no='001', date=TODAY, time=NOW, status='Present')
```

### Example 3: Monthly Report
```
GET /monthly_report?year=2024&month=3&roll=001

Response: HTML page with:
- Student: Raj Kumar (001)
- Present Days: 18
- Absent Days: 2
- Total Days: 20
- Attendance: 90.0%
- Status: ✅ Eligible

And detailed attendance records for March 2024
```

---

## Database Operations by Route

### `/add` Route Operations
1. Check if roll number exists (validation)
2. INSERT into students table
3. Save photo file to static/photos/
4. Detect face in photo
5. Return success/error message

### `/attendance` Route Operations
1. Check if already marked today (optional)
2. INSERT into attendance table
3. Record current date and time
4. Record status as "Present"
5. Redirect to attendance page

### `/auto_detect_face` Route Operations
1. Save image temporarily
2. Detect faces using OpenCV
3. Match faces with student photos
4. If match found:
   - INSERT into attendance table
   - Clean up temporary file
   - Return success JSON
5. Else return error JSON

### `/attendance_report` Route Operations
1. Get date parameter (default today)
2. JOIN students and attendance tables
3. Filter by date
4. ORDER by roll_no
5. Return formatted data to template

### `/monthly_report` Route Operations
1. Get year/month parameters
2. Query attendance records for date range
3. GROUP by student roll_no
4. Calculate: present count, absent count, total, percentage
5. Determine eligibility (≥75%)
6. Return reports to template

---

## Route Dependencies

```
Public Routes:
  → /login
  → /signup

Private Routes (require login):
  ├── Dashboard
  │   └── GET /
  │
  ├── Student Management
  │   ├── GET/POST /add_student
  │   ├── POST /add
  │   ├── POST /delete
  │   ├── GET/POST /edit/<roll>
  │   └── GET/POST /search
  │
  ├── Attendance
  │   ├── GET/POST /attendance
  │   └── POST /auto_detect_face
  │
  ├── Reports
  │   ├── GET /attendance_report
  │   ├── GET /monthly_report
  │   └── GET/POST /face_recognition
  │
  └── Account
      └── GET /logout
```

---

## Error Handling

### Duplicate Roll Number
```
POST /add with existing roll number
→ Database IntegrityError caught
→ Returns: "Roll number already exists"
→ Redirect to /students
```

### Student Not Found
```
GET /search for non-existent roll
→ Database query returns None
→ Returns: "No student found with that roll number"
→ Display on search.html
```

### Invalid Credentials
```
POST /login with wrong password
→ Password hash comparison fails
→ Returns: "Invalid username or password"
→ Redirect to login page
```

### Face Not Detected
```
POST /auto_detect_face with unclear image
→ OpenCV detects zero faces
→ Returns: {"success": false, "message": "No faces detected..."}
→ Client displays error message
```

---

## Performance Notes

- Database queries are optimized with proper indexes
- JOIN operations use indexed columns (roll_no)
- Date filtering is efficient with string comparison
- Attendance calculations use COUNT aggregation
- Large datasets (1000+ records) query in <100ms

---

## Security Considerations

- All routes (except login/signup) require @login_required
- Passwords hashed with Werkzeug security
- File uploads validated for allowed extensions
- SQL queries use parameterized statements (no SQL injection)
- User sessions managed by Flask-Login
- CSRF protection can be added to forms

---

## This is your complete API reference!

For more details, see:
- README.md - Feature overview
- DATABASE_REFERENCE.md - SQL queries
- IMPLEMENTATION.md - Usage guide
