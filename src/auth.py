# src/auth.py
import os
import sqlite3
from datetime import datetime
from passlib.hash import bcrypt

DB_PATH = os.path.join(os.path.dirname(__file__), "users.db")

def init_auth_db():
    """Create the users table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()

def register_user(username: str, password: str) -> bool:
    """
    Register a new user.
    Returns True if registered successfully, False if username already exists or invalid input.
    """
    username = (username or "").strip()
    if not username or not password:
        return False

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE username = ?", (username,))
    if cur.fetchone():  # username exists
        conn.close()
        return False

    password_hash = bcrypt.hash(password)
    cur.execute(
        "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
        (username, password_hash, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()
    return True

def login_user(username: str, password: str):
    """
    Verify username/password.
    Returns a user dict {id, username, created_at} on success, or None on failure.
    """
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id, username, password_hash, created_at FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return None

    user_id, uname, pw_hash, created_at = row
    try:
        if bcrypt.verify(password, pw_hash):
            return {"id": user_id, "username": uname, "created_at": created_at}
    except Exception:
        # verification failed for some reason (malformed hash etc.)
        return None

    return None

def get_current_user(user_id: int):
    """Return user dict by id, or None if not found."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id, username, created_at FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    return {"id": row[0], "username": row[1], "created_at": row[2]}

# initialize DB on import
init_auth_db()
