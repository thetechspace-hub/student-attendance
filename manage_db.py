"""
Database Initialization & Management Guide
==========================================

This script helps initialize and manage the Smart Attendance System database.
"""

import sqlite3
import os
from datetime import date, timedelta
import random

DATABASE = os.path.join(os.path.dirname(__file__), 'database.db')

def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database tables"""
    print("Initializing database...")
    with get_db() as conn:
        # Create students table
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
        
        # Create attendance table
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
    print("✓ Database initialized successfully!")

def add_sample_students():
    """Add sample students for testing"""
    sample_data = [
        ('001', 'Raj Kumar', 'Ramesh Kumar', 'Priya Devi'),
        ('002', 'Ananya Singh', 'Arjun Singh', 'Meera Singh'),
        ('003', 'Vikram Patel', 'Vikas Patel', 'Sunita Patel'),
        ('004', 'Diya Sharma', 'Deepak Sharma', 'Anjali Sharma'),
        ('005', 'Arun Reddy', 'Anil Reddy', 'Lakshmi Reddy'),
    ]
    
    try:
        with get_db() as conn:
            for roll_no, name, father, mother in sample_data:
                conn.execute('''
                    INSERT OR IGNORE INTO students 
                    (roll_no, name, father_name, mother_name, photo_path)
                    VALUES (?, ?, ?, ?, ?)
                ''', (roll_no, name, father, mother, ''))
            conn.commit()
        print("✓ Sample students added successfully!")
        list_students()
    except Exception as e:
        print(f"✗ Error adding students: {e}")

def add_sample_attendance():
    """Add sample attendance records for testing"""
    try:
        with get_db() as conn:
            students = conn.execute('SELECT roll_no FROM students').fetchall()
            
            # Add attendance for last 30 days
            for i in range(30):
                current_date = (date.today() - timedelta(days=i)).strftime("%Y-%m-%d")
                
                for student in students:
                    roll_no = student['roll_no']
                    
                    # Random attendance: 80% present, 20% absent
                    status = 'Present' if random.random() < 0.8 else 'Absent'
                    time = f"09:{random.randint(0, 59):02d}:00"
                    
                    conn.execute('''
                        INSERT OR IGNORE INTO attendance
                        (roll_no, date, time, status)
                        VALUES (?, ?, ?, ?)
                    ''', (roll_no, current_date, time, status))
            
            conn.commit()
        print("✓ Sample attendance records added!")
        show_attendance_summary()
    except Exception as e:
        print(f"✗ Error adding attendance: {e}")

def list_students():
    """List all students in database"""
    try:
        with get_db() as conn:
            students = conn.execute('SELECT roll_no, name FROM students ORDER BY roll_no').fetchall()
            
            print("\n📚 Students in Database:")
            print("-" * 40)
            for student in students:
                print(f"  Roll No: {student['roll_no']:<5} | Name: {student['name']}")
            print(f"\nTotal: {len(students)} students")
    except Exception as e:
        print(f"✗ Error listing students: {e}")

def show_attendance_summary():
    """Show attendance summary"""
    try:
        with get_db() as conn:
            today = date.today().strftime("%Y-%m-%d")
            
            # Today's attendance count
            today_count = conn.execute(
                'SELECT COUNT(*) as count FROM attendance WHERE date = ? AND status = ?',
                (today, 'Present')
            ).fetchone()['count']
            
            # Total records
            total_records = conn.execute(
                'SELECT COUNT(*) as count FROM attendance'
            ).fetchone()['count']
            
            print("\n📊 Attendance Summary:")
            print("-" * 40)
            print(f"  Total Records: {total_records}")
            print(f"  Today's Present: {today_count}")
    except Exception as e:
        print(f"✗ Error getting summary: {e}")

def export_monthly_report(year, month):
    """Export monthly report for all students"""
    try:
        with get_db() as conn:
            date_prefix = f"{year:04d}-{month:02d}"
            
            students = conn.execute('SELECT roll_no, name FROM students ORDER BY roll_no').fetchall()
            
            print(f"\n📈 Monthly Report - {month}/{year}")
            print("=" * 80)
            print(f"{'Roll':<6} {'Name':<25} {'Present':<10} {'Absent':<10} {'%':<8} {'Status':<15}")
            print("-" * 80)
            
            for student in students:
                roll_no = student['roll_no']
                name = student['name']
                
                # Get attendance for the month
                records = conn.execute('''
                    SELECT status FROM attendance
                    WHERE roll_no = ? AND date LIKE ?
                ''', (roll_no, f"{date_prefix}%")).fetchall()
                
                present = sum(1 for r in records if r['status'] == 'Present')
                absent = sum(1 for r in records if r['status'] == 'Absent')
                total = present + absent
                
                if total > 0:
                    percentage = (present / total) * 100
                else:
                    percentage = 0
                
                status = "Eligible" if percentage >= 75 else f"Below {percentage:.1f}%"
                
                print(f"{roll_no:<6} {name:<25} {present:<10} {absent:<10} {percentage:<8.1f} {status:<15}")
            
            print("=" * 80)
    except Exception as e:
        print(f"✗ Error generating report: {e}")

def verify_schema():
    """Verify the database schema"""
    print("\n🔍 Database Schema Verification:")
    print("=" * 40)
    
    try:
        with get_db() as conn:
            # Check students table
            cursor = conn.execute("PRAGMA table_info(students)")
            students_cols = cursor.fetchall()
            
            print("\n📚 Students Table:")
            for col in students_cols:
                print(f"  {col['name']:<20} {col['type']:<15}")
            
            # Check attendance table
            cursor = conn.execute("PRAGMA table_info(attendance)")
            attendance_cols = cursor.fetchall()
            
            print("\n📅 Attendance Table:")
            for col in attendance_cols:
                print(f"  {col['name']:<20} {col['type']:<15}")
            
            print("\n✓ Schema verification complete!")
    except Exception as e:
        print(f"✗ Error verifying schema: {e}")

def clear_database():
    """Clear all data from tables (for testing)"""
    confirm = input("⚠️  Are you sure you want to clear all data? (yes/no): ")
    if confirm.lower() == 'yes':
        try:
            with get_db() as conn:
                conn.execute('DELETE FROM attendance')
                conn.execute('DELETE FROM students')
                conn.commit()
            print("✓ Database cleared!")
        except Exception as e:
            print(f"✗ Error clearing database: {e}")
    else:
        print("Operation cancelled.")

def main():
    """Main menu"""
    while True:
        print("\n" + "="*50)
        print("Smart Attendance System - Database Manager")
        print("="*50)
        print("1. Initialize Database")
        print("2. Add Sample Students")
        print("3. Add Sample Attendance Records")
        print("4. List All Students")
        print("5. Show Attendance Summary")
        print("6. Export Monthly Report")
        print("7. Verify Database Schema")
        print("8. Clear Database (Testing Only)")
        print("9. Exit")
        print("-"*50)
        
        choice = input("Select an option (1-9): ").strip()
        
        if choice == '1':
            init_db()
        elif choice == '2':
            init_db()
            add_sample_students()
        elif choice == '3':
            init_db()
            add_sample_attendance()
        elif choice == '4':
            list_students()
        elif choice == '5':
            show_attendance_summary()
        elif choice == '6':
            year = int(input("Enter year (e.g., 2024): "))
            month = int(input("Enter month (1-12): "))
            export_monthly_report(year, month)
        elif choice == '7':
            verify_schema()
        elif choice == '8':
            clear_database()
        elif choice == '9':
            print("Exiting...")
            break
        else:
            print("❌ Invalid option. Please try again.")

if __name__ == "__main__":
    # Auto-initialize on first run
    if not os.path.exists(DATABASE):
        print("First run detected. Initializing database...\n")
        init_db()
        verify_schema()
    
    main()
