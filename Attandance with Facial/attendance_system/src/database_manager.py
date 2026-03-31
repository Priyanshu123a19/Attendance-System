import sqlite3
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_file="database/attendance.db"):
        self.db_file = db_file
        self.create_tables()
    
    def create_tables(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        # Create students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                face_encoding BLOB
            )
        ''')
        
        # Create attendance table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT,
                date DATE,
                time TIME,
                FOREIGN KEY (student_id) REFERENCES students (student_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_student(self, student_id, name, face_encoding):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO students (student_id, name, face_encoding) VALUES (?, ?, ?)",
            (student_id, name, face_encoding)
        )
        
        conn.commit()
        conn.close()
    
    def mark_attendance(self, student_id):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        current_date = datetime.now().date()
        current_time = datetime.now().time()
        
        # Check if attendance already marked for today
        cursor.execute(
            "SELECT * FROM attendance WHERE student_id = ? AND date = ?",
            (student_id, current_date)
        )
        
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO attendance (student_id, date, time) VALUES (?, ?, ?)",
                (student_id, current_date, current_time)
            )
            conn.commit()
            conn.close()
            return True
        
        conn.close()
        return False