from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import os
import base64
import re
import cv2
import numpy as np
import json
import sqlite3
from datetime import datetime, date
from PIL import Image

app = Flask(__name__)
app.secret_key = 'efe4f93c178d9ade11f25b3314f98a86'  # Change in production
DATABASE = os.path.join(app.root_path, 'database.db')

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'photos')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database tables"""
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                father_name TEXT,
                mother_name TEXT,
                photo_path TEXT
            )
        ''')
        
        conn.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY (roll_no) REFERENCES students (roll_no)
            )
        ''')
        conn.commit()

# Initialize database
init_db()

# Database Helper Functions (KEEP THESE - THEY WORK)
def add_student_db(roll_no, name, father_name, mother_name, photo_path=''):
    try:
        with get_db() as conn:
            conn.execute('''
                INSERT INTO students (roll_no, name, father_name, mother_name, photo_path)
                VALUES (?, ?, ?, ?, ?)
            ''', (roll_no, name, father_name, mother_name, photo_path))
            conn.commit()
        return True, "Student added successfully"
    except sqlite3.IntegrityError:
        return False, "Roll number already exists"
    except Exception as e:
        return False, f"Error: {str(e)}"

def get_all_students():
    try:
        with get_db() as conn:
            rows = conn.execute('SELECT * FROM students ORDER BY roll_no').fetchall()
            return [dict(row) for row in rows]
    except Exception as e:
        print(f"Error fetching students: {e}")
        return []

def get_student_by_roll(roll_no):
    try:
        with get_db() as conn:
            row = conn.execute(
                'SELECT * FROM students WHERE roll_no = ?',
                (roll_no,)
            ).fetchone()
            return dict(row) if row else None
    except Exception as e:
        print(f"Error fetching student: {e}")
        return None

def delete_student_db(roll_no):
    try:
        with get_db() as conn:
            conn.execute('DELETE FROM students WHERE roll_no = ?', (roll_no,))
            conn.commit()
        return True, "Student deleted successfully"
    except Exception as e:
        return False, f"Error: {str(e)}"

def mark_attendance_db(roll_no, status="Present"):
    try:
        today = date.today().strftime("%Y-%m-%d")
        current_time = datetime.now().strftime("%H:%M:%S")
        
        with get_db() as conn:
            existing = conn.execute(
                'SELECT id FROM attendance WHERE roll_no = ? AND date = ?',
                (roll_no, today)
            ).fetchone()
            
            if existing:
                conn.execute(
                    'UPDATE attendance SET status = ?, time = ? WHERE roll_no = ? AND date = ?',
                    (status, current_time, roll_no, today)
                )
            else:
                conn.execute('''
                    INSERT INTO attendance (roll_no, date, time, status)
                    VALUES (?, ?, ?, ?)
                ''', (roll_no, today, current_time, status))
            
            conn.commit()
        return True, f"Attendance marked as {status}"
    except Exception as e:
        return False, f"Error: {str(e)}"

def get_attendance_by_date(attendance_date):
    try:
        with get_db() as conn:
            rows = conn.execute('''
                SELECT a.id, a.roll_no, a.date, a.time, a.status, s.name
                FROM attendance a
                JOIN students s ON a.roll_no = s.roll_no
                WHERE a.date = ?
                ORDER BY a.roll_no
            ''', (attendance_date,)).fetchall()
            return [dict(row) for row in rows]
    except Exception as e:
        print(f"Error fetching attendance: {e}")
        return []

def get_students_with_photos():
    """Get students who have photos for face recognition"""
    try:
        with get_db() as conn:
            rows = conn.execute('''
                SELECT roll_no, name, photo_path 
                FROM students 
                WHERE photo_path IS NOT NULL AND photo_path != ''
                ORDER BY roll_no
            ''').fetchall()
            return [dict(row) for row in rows]
    except Exception as e:
        print(f"Error fetching students with photos: {e}")
        return []

# User Management
class User(UserMixin):
    def __init__(self, id, username, password_hash):
        self.id = id
        self.username = username
        self.password_hash = password_hash

@login_manager.user_loader
def load_user(user_id):
    users_file = os.path.join(app.root_path, 'users.json')
    if os.path.exists(users_file):
        with open(users_file, 'r') as f:
            users = json.load(f)
        if user_id in users:
            return User(user_id, users[user_id]['username'], users[user_id]['password_hash'])
    return None

# File handling functions
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_photo_data(photo_data, roll):
    if not photo_data:
        return ""
    match = re.match(r'^data:image/(png|jpe?g|gif);base64,(.+)$', photo_data)
    if not match:
        return ""
    ext, b64 = match.groups()
    photo_bytes = base64.b64decode(b64)
    filename = secure_filename(f"{roll}_photo.{ext}")
    path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    with open(path, 'wb') as f:
        f.write(photo_bytes)
    return filename

def detect_face(image_path):
    try:
        image = cv2.imread(image_path)
        if image is None:
            return False, "Could not load image"
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.05, minNeighbors=3, minSize=(40, 40))
        
        if len(faces) == 0:
            profile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_profileface.xml')
            faces = profile_cascade.detectMultiScale(gray, scaleFactor=1.05, minNeighbors=3, minSize=(40, 40))
        
        return len(faces) > 0, f"Detected {len(faces)} face(s)"
    except Exception as e:
        return False, f"Error: {str(e)}"

def compare_faces_simple(face_region1, face_region2):
    try:
        if face_region1 is None or face_region2 is None:
            return 0.0
        
        h1, w1 = face_region1.shape[:2]
        face2_resized = cv2.resize(face_region2, (w1, h1))
        
        hist1 = cv2.calcHist([face_region1], [0], None, [256], [0, 256])
        hist2 = cv2.calcHist([face2_resized], [0], None, [256], [0, 256])
        cv2.normalize(hist1, hist1)
        cv2.normalize(hist2, hist2)
        hist_score = cv2.compareHist(hist1, hist2, cv2.HISTCMP_BHATTACHARYYA)
        hist_similarity = 1 - hist_score
        
        diff = cv2.absdiff(face_region1, face2_resized)
        pixel_similarity = 1 - (np.mean(diff) / 255.0)
        
        return max(0, min(1, (hist_similarity * 0.6) + (pixel_similarity * 0.4)))
    except:
        return 0.0

def detect_and_match_faces(image_path):
    """Detect face and match with student photos"""
    try:
        image = cv2.imread(image_path)
        if image is None:
            return None, 0, "Could not load image"
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        
        if len(faces) == 0:
            return None, 0, "No face detected"
        
        largest_face = max(faces, key=lambda f: f[2] * f[3])
        x, y, w, h = largest_face
        detected_face_region = image[y:y+h, x:x+w]
        
        students_with_photos = get_students_with_photos()
        if not students_with_photos:
            return None, 0, "No students with photos"
        
        best_match = None
        best_score = 0
        threshold = 0.4
        
        for student in students_with_photos:
            photo_path = os.path.join(app.config['UPLOAD_FOLDER'], student['photo_path'])
            if not os.path.exists(photo_path):
                continue
            
            student_image = cv2.imread(photo_path)
            if student_image is None:
                continue
            
            student_gray = cv2.cvtColor(student_image, cv2.COLOR_BGR2GRAY)
            student_faces = face_cascade.detectMultiScale(student_gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
            
            if len(student_faces) == 0:
                continue
            
            sx, sy, sw, sh = max(student_faces, key=lambda f: f[2] * f[3])
            student_face_region = student_image[sy:sy+sh, sx:sx+sw]
            
            similarity = compare_faces_simple(detected_face_region, student_face_region)
            
            if similarity > best_score and similarity >= threshold:
                best_score = similarity
                best_match = {
                    'roll_no': student['roll_no'],
                    'name': student['name'],
                    'photo_path': student['photo_path']
                }
        
        if best_match:
            return best_match, best_score, f"Matched {best_match['name']} ({best_score*100:.1f}%)"
        return None, best_score, "No confident match found"
    
    except Exception as e:
        return None, 0, f"Error: {str(e)}"

# Routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        users_file = os.path.join(app.root_path, 'users.json')
        if os.path.exists(users_file):
            with open(users_file, 'r') as f:
                users = json.load(f)
            for user_id, user_data in users.items():
                if (user_data['username'] == username and 
                    check_password_hash(user_data['password_hash'], password)):
                    user = User(user_id, username, user_data['password_hash'])
                    login_user(user)
                    return redirect(url_for('dashboard'))
        flash('Invalid credentials')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('Passwords do not match')
            return redirect(url_for('signup'))
        
        users_file = os.path.join(app.root_path, 'users.json')
        users = {}
        if os.path.exists(users_file):
            with open(users_file, 'r') as f:
                users = json.load(f)
        
        if any(u['username'] == username for u in users.values()):
            flash('Username exists')
            return redirect(url_for('signup'))
        
        user_id = str(len(users) + 1)
        users[user_id] = {
            'username': username,
            'password_hash': generate_password_hash(password)
        }
        
        with open(users_file, 'w') as f:
            json.dump(users, f)
        
        flash('Account created! Please login.')
        return redirect(url_for('login'))
    
    return render_template('signup.html')

@app.route("/")
@login_required
def dashboard():
    students = get_all_students()
    students_with_photos_list = get_students_with_photos()

    total_students = len(students)
    students_with_photos = len(students_with_photos_list)

    return render_template(
        "dashboard.html",
        students=students,
        total_students=total_students,
        students_with_photos=students_with_photos
    )

# @app.route("/")
# @login_required
# def dashboard():
#     students = get_all_students()
#     return render_template("dashboard.html", students=students, total_students=len(students))

@app.route("/students")
@login_required
def students():
    students_list = get_all_students()
    return render_template("students.html", students=students_list)

@app.route("/search", methods=["GET", "POST"])
@login_required
def search():
    student = None
    error = None
    
    if request.method == "POST":
        roll = request.form.get("roll", "").strip()
        if not roll:
            error = "Please enter a roll number"
        else:
            student = get_student_by_roll(roll)
            if not student:
                error = f"Student with roll number '{roll}' not found"
    
    return render_template("search.html", student=student, error=error)

@app.route("/add_student")
@login_required
def add_student():
    return render_template("add_student.html")

@app.route("/add", methods=["POST"])
@login_required
def add():
    name = request.form.get("name", "").strip()
    roll = request.form.get("roll", "").strip()
    father = request.form.get("father", "").strip()
    mother = request.form.get("mother", "").strip()

    photo_file = request.files.get("photo")
    photo_data = request.form.get("photo_data", "")
    photo_filename = ""

    if photo_file and photo_file.filename and allowed_file(photo_file.filename):
        filename = secure_filename(photo_file.filename)
        photo_filename = f"{roll}_{filename}"
        photo_file.save(os.path.join(app.config['UPLOAD_FOLDER'], photo_filename))
    elif photo_data:
        photo_filename = save_photo_data(photo_data, roll)

    if not roll or not name:
        flash('Roll number and name required')
        return redirect("/add_student")

    existing_student = get_student_by_roll(roll)
    if existing_student:
        flash('Roll number already exists!')
        return redirect("/students")

    success, message = add_student_db(roll, name, father, mother, photo_filename)
    
    if success:
        if photo_filename:
            photo_path = os.path.join(app.config['UPLOAD_FOLDER'], photo_filename)
            detected, msg = detect_face(photo_path)
            flash(f'Student added! Face detection: {"✓" if detected else "✗"}')
        else:
            flash(message)
    else:
        flash(message)
    
    return redirect("/students")

@app.route("/delete/<roll>", methods=["POST"])
@login_required
def delete(roll):
    student = get_student_by_roll(roll)
    if student and student['photo_path']:
        photo_path = os.path.join(app.config['UPLOAD_FOLDER'], student['photo_path'])
        if os.path.exists(photo_path):
            os.remove(photo_path)

    success, message = delete_student_db(roll)
    flash(message)
    return redirect("/students")

@app.route("/attendance", methods=["GET", "POST"])
@login_required
def attendance():
    if request.method == "POST":
        roll = request.form.get("roll", "").strip()
        if roll:
            student = get_student_by_roll(roll)
            if student:
                success, msg = mark_attendance_db(roll)
                flash(msg)
            else:
                flash("Student not found")
        return redirect("/attendance")
    
    today = date.today().strftime("%Y-%m-%d")
    students = get_all_students()
    today_attendance = get_attendance_by_date(today)
    marked_rolls = {record['roll_no'] for record in today_attendance}
    
    return render_template("attendance.html", 
                         today=today,
                         students=students,
                         marked_rolls=marked_rolls)

@app.route("/auto_detect_face", methods=["POST"])
@login_required
def auto_detect_face():
    try:
        photo_data = request.json.get("photo_data", "")
        if not photo_data:
            return jsonify({"success": False, "message": "No photo data"})
        
        temp_filename = save_photo_data(photo_data, "temp_auto")
        if not temp_filename:
            return jsonify({"success": False, "message": "Failed to save image"})
        
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], temp_filename)
        matched_student, confidence, message = detect_and_match_faces(temp_path)
        
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        if matched_student:
            today = date.today().strftime("%Y-%m-%d")
            # Check if already marked (simplified)
            success, msg = mark_attendance_db(matched_student['roll_no'])
            return jsonify({
                "success": success,
                "message": msg,
                "student": matched_student,
                "confidence": confidence
            })
        else:
            return jsonify({"success": False, "message": message})
    
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

@app.route("/attendance_report")
@login_required
def attendance_report():
    date_str = request.args.get("date", date.today().strftime("%Y-%m-%d"))
    records = get_attendance_by_date(date_str)
    students = get_all_students()
    return render_template("attendance_report.html", records=records, date=date_str, students=students)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)