import os
import sqlite3
from datetime import datetime
import json

DB_PATH = os.path.join(os.path.dirname(__file__), "uploads.db")

def init_db():
    """Initialize the database and create uploads table if it doesn’t exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS uploads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            filename TEXT,
            uploaded_at TEXT,
            file_size INTEGER,
            cleaned INTEGER,
            log TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_upload_record(user_id, filename, cleaned=False, log=None, file_size=0):
    """Save an upload record for a specific user."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO uploads (user_id, filename, uploaded_at, file_size, cleaned, log) VALUES (?, ?, ?, ?, ?, ?)",
        (str(user_id), filename, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), file_size, 1 if cleaned else 0, json.dumps(log) if log else None)
    )
    conn.commit()
    record_id = cursor.lastrowid
    conn.close()
    return record_id

def get_user_records(user_id):
    """Fetch all uploaded file records for a specific user."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, filename, uploaded_at, file_size, cleaned FROM uploads WHERE user_id=? ORDER BY uploaded_at DESC",
        (str(user_id),)
    )
    rows = cursor.fetchall()
    conn.close()
    records = [
        {"id": r[0], "filename": r[1], "created_at": r[2], "file_size": r[3], "cleaned": bool(r[4])} 
        for r in rows
    ]
    return records

# Initialize DB when module is imported
init_db()
