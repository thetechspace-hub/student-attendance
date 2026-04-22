"""
Quick test script to verify the database schema and functions
"""
import sqlite3
import os

DATABASE = os.path.join(os.path.dirname(__file__), 'database.db')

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
        print("✓ Database tables created successfully")

def verify_schema():
    """Verify the database schema"""
    with get_db() as conn:
        # Check students table
        cursor = conn.execute("PRAGMA table_info(students)")
        students_cols = cursor.fetchall()
        
        print("\n📚 Students Table Structure:")
        for col in students_cols:
            print(f"  - {col['name']}: {col['type']}")
        
        # Check attendance table
        cursor = conn.execute("PRAGMA table_info(attendance)")
        attendance_cols = cursor.fetchall()
        
        print("\n📅 Attendance Table Structure:")
        for col in attendance_cols:
            print(f"  - {col['name']}: {col['type']}")

if __name__ == "__main__":
    print("Initializing SQLite Database...")
    init_db()
    verify_schema()
    print("\n✅ Database setup complete!")
