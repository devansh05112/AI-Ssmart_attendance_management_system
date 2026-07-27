import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

from database.db import get_connection


conn = get_connection()

cursor = conn.cursor()


# ---------------- ADMIN TABLE ----------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS admin (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    username TEXT UNIQUE,

    password TEXT

)
""")


# ---------------- STUDENTS TABLE ----------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    roll_no TEXT UNIQUE,

    name TEXT,

    course TEXT,

    year TEXT,

    department TEXT,

    email TEXT,

    phone TEXT

)
""")


# ---------------- ATTENDANCE TABLE ----------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    student_id INTEGER,

    date TEXT,

    time TEXT,

    status TEXT,

    FOREIGN KEY(student_id)
    REFERENCES students(id)

)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS settings(

id INTEGER PRIMARY KEY,

college_name TEXT,

college_logo TEXT,

camera_index INTEGER,

attendance_start TEXT,

attendance_end TEXT

)
""")

cursor.execute("""
INSERT OR IGNORE INTO settings
(
id,
college_name,
college_logo,
camera_index,
attendance_start,
attendance_end
)
VALUES
(
1,
'AI Attendance System',
'',
0,
'09:00',
'17:00'
)
""")


# ---------------- CREATE DEFAULT ADMIN ----------------

cursor.execute("""
INSERT OR IGNORE INTO admin
(username,password)
VALUES
('admin','admin123')
""")


conn.commit()

conn.close()


print("Database created successfully!")