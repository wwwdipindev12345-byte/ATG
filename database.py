import sqlite3
from datetime import datetime

DB_NAME = "timetable.db"

# ─────────────────────────────────────────────────────────────────
# CONNECTION
# ─────────────────────────────────────────────────────────────────
def get_connection():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

# ─────────────────────────────────────────────────────────────────
# INITIALIZE ALL TABLES
# ─────────────────────────────────────────────────────────────────
def initialize_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS teachers (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT NOT NULL,
            subjects TEXT NOT NULL,
            added_at TEXT
        );

        CREATE TABLE IF NOT EXISTS subjects (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT NOT NULL,
            frequency INTEGER NOT NULL,
            added_at  TEXT
        );

        CREATE TABLE IF NOT EXISTS classrooms (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            room_name TEXT NOT NULL,
            capacity  INTEGER NOT NULL,
            added_at  TEXT
        );

        CREATE TABLE IF NOT EXISTS timetable (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            day       TEXT NOT NULL,
            time_slot TEXT NOT NULL,
            subject   TEXT NOT NULL,
            teacher   TEXT NOT NULL,
            room      TEXT NOT NULL,
            generated_at TEXT
        );

        CREATE TABLE IF NOT EXISTS generation_log (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            generated_at TEXT,
            total_slots  INTEGER,
            status       TEXT
        );
    """)
    conn.commit()

    # ── Seed sample data (only once) ──
    cursor.execute("SELECT COUNT(*) FROM teachers")
    if cursor.fetchone()[0] == 0:
        sample_teachers = [
            ("Dr. Arun Kumar",    "Mathematics, Statistics",   datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("Prof. Priya S.",    "Physics, Electronics",      datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("Mrs. Latha R.",     "Computer Science, AI",      datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("Mr. Rajan P.",      "English, Communication",    datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("Dr. Meena V.",      "Chemistry, Biology",        datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ]
        cursor.executemany(
            "INSERT INTO teachers (name, subjects, added_at) VALUES (?,?,?)",
            sample_teachers
        )

    cursor.execute("SELECT COUNT(*) FROM subjects")
    if cursor.fetchone()[0] == 0:
        sample_subjects = [
            ("Mathematics",    5, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("Physics",        4, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("Computer Science",4, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("English",        3, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("AI & ML",        4, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("Chemistry",      3, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("Statistics",     2, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ]
        cursor.executemany(
            "INSERT INTO subjects (name, frequency, added_at) VALUES (?,?,?)",
            sample_subjects
        )

    cursor.execute("SELECT COUNT(*) FROM classrooms")
    if cursor.fetchone()[0] == 0:
        sample_rooms = [
            ("Room A101", 60, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("Room B202", 45, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("Lab C301",  30, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("Hall D101", 80, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ]
        cursor.executemany(
            "INSERT INTO classrooms (room_name, capacity, added_at) VALUES (?,?,?)",
            sample_rooms
        )

    conn.commit()
    conn.close()

# ─────────────────────────────────────────────────────────────────
# TEACHERS CRUD
# ─────────────────────────────────────────────────────────────────
def add_teacher(name, subjects):
    conn = get_connection()
    conn.execute(
        "INSERT INTO teachers (name, subjects, added_at) VALUES (?, ?, ?)",
        (name, subjects, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()

def get_teachers():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM teachers ORDER BY id DESC").fetchall()
    conn.close()
    return rows

def delete_teacher(teacher_id):
    conn = get_connection()
    conn.execute("DELETE FROM teachers WHERE id=?", (teacher_id,))
    conn.commit()
    conn.close()

# ─────────────────────────────────────────────────────────────────
# SUBJECTS CRUD
# ─────────────────────────────────────────────────────────────────
def add_subject(name, frequency):
    conn = get_connection()
    conn.execute(
        "INSERT INTO subjects (name, frequency, added_at) VALUES (?, ?, ?)",
        (name, frequency, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()

def get_subjects():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM subjects ORDER BY frequency DESC").fetchall()
    conn.close()
    return rows

def delete_subject(subject_id):
    conn = get_connection()
    conn.execute("DELETE FROM subjects WHERE id=?", (subject_id,))
    conn.commit()
    conn.close()

# ─────────────────────────────────────────────────────────────────
# CLASSROOMS CRUD
# ─────────────────────────────────────────────────────────────────
def add_classroom(room_name, capacity):
    conn = get_connection()
    conn.execute(
        "INSERT INTO classrooms (room_name, capacity, added_at) VALUES (?, ?, ?)",
        (room_name, capacity, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()

def get_classrooms():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM classrooms ORDER BY id DESC").fetchall()
    conn.close()
    return rows

def delete_classroom(room_id):
    conn = get_connection()
    conn.execute("DELETE FROM classrooms WHERE id=?", (room_id,))
    conn.commit()
    conn.close()

# ─────────────────────────────────────────────────────────────────
# TIMETABLE
# ─────────────────────────────────────────────────────────────────
def save_timetable(schedule):
    conn = get_connection()
    conn.execute("DELETE FROM timetable")
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for entry in schedule:
        conn.execute(
            "INSERT INTO timetable (day, time_slot, subject, teacher, room, generated_at) VALUES (?,?,?,?,?,?)",
            (entry["day"], entry["slot"], entry["subject"], entry["teacher"], entry["room"], ts)
        )
    # Log generation
    conn.execute(
        "INSERT INTO generation_log (generated_at, total_slots, status) VALUES (?,?,?)",
        (ts, len(schedule), "Success")
    )
    conn.commit()
    conn.close()

def get_timetable():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM timetable ORDER BY day, time_slot").fetchall()
    conn.close()
    return rows

def get_generation_log():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM generation_log ORDER BY id DESC").fetchall()
    conn.close()
    return rows

def clear_all_data():
    conn = get_connection()
    conn.execute("DELETE FROM teachers")
    conn.execute("DELETE FROM subjects")
    conn.execute("DELETE FROM classrooms")
    conn.execute("DELETE FROM timetable")
    conn.execute("DELETE FROM generation_log")
    conn.commit()
    conn.close()
