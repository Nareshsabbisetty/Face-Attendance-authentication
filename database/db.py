import sqlite3
import datetime
from pathlib import Path

DB_PATH = Path("attendance_system.db")

def verify_db_exists():
    """Initializes the database with required tables if they don't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            face_encoding BLOB NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Attendance Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')

    conn.commit()
    conn.close()

def get_connection():
    """Returns a connection to the database."""
    return sqlite3.connect(DB_PATH)

def register_user(name, face_data):
    """Registers a new user with their face data (blob)."""
    # If face_data is numpy, convert to bytes. If bytes, use as is.
    if hasattr(face_data, 'tobytes'):
        encoding_bytes = face_data.tobytes()
    else:
        encoding_bytes = face_data
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (name, face_encoding) VALUES (?, ?)", (name, encoding_bytes))
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()
    return user_id

def log_attendance(user_id, status="PUNCH_IN"):
    """Logs an attendance record."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO attendance (user_id, status) VALUES (?, ?)", (user_id, status))
    conn.commit()
    conn.close()

def get_all_users():
    """Retrieves all users and their encodings."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, face_encoding FROM users")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_attendance_history():
    """Retrieves attendance history with user names."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT a.timestamp, u.name, a.status 
        FROM attendance a
        JOIN users u ON a.user_id = u.id
        ORDER BY a.timestamp DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    return rows
