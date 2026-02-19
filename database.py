import sqlite3

# Create connection
conn = sqlite3.connect("students.db", check_same_thread=False)
cursor = conn.cursor()

# Create table if not exists
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    sid TEXT PRIMARY KEY,
    name TEXT,
    course TEXT,
    semester TEXT,
    specialization TEXT,
    present_days INTEGER,
    total_days INTEGER,
    marks INTEGER,
    fees_paid INTEGER,
    total_fees INTEGER
)
""")
conn.commit()
