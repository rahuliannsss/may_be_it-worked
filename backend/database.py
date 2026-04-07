import sqlite3
from datetime import datetime
from pathlib import Path
import hashlib
import secrets

DB_PATH = Path(__file__).resolve().parent.parent / "news_history.db"

_connection = None


def _get_connection():
    global _connection
    if _connection is None:
        _connection = sqlite3.connect(DB_PATH, check_same_thread=False)
        _connection.row_factory = sqlite3.Row
    return _connection


def _hash_password(password: str, salt: str = None) -> tuple:
    if salt is None:
        salt = secrets.token_hex(32)
    hashed = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100000)
    return hashed.hex(), salt


def init_db():
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS Users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            name TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS News_Input (
            input_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            input_type TEXT NOT NULL,
            input_content TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES Users(user_id)
        )
        """
    )
    
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS Predictions (
            prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            input_id INTEGER NOT NULL,
            user_id INTEGER,
            result TEXT NOT NULL,
            confidence_score REAL NOT NULL,
            processed_text TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(input_id) REFERENCES News_Input(input_id),
            FOREIGN KEY(user_id) REFERENCES Users(user_id)
        )
        """
    )
    
    conn.commit()


def register_user(email: str, password: str, name: str = None) -> int:
    conn = _get_connection()
    cursor = conn.cursor()
    created_at = datetime.utcnow().isoformat()
    
    password_hash, password_salt = _hash_password(password)
    
    try:
        cursor.execute(
            "INSERT INTO Users (email, password_hash, password_salt, name, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (email, password_hash, password_salt, name, created_at, created_at),
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        raise ValueError("Email already registered.")


def login_user(email: str, password: str) -> int:
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT user_id, password_hash, password_salt FROM Users WHERE email = ?", (email,))
    row = cursor.fetchone()
    
    if not row:
        raise ValueError("Invalid email or password.")
    
    user_id, stored_hash, salt = row["user_id"], row["password_hash"], row["password_salt"]
    hashed, _ = _hash_password(password, salt)
    
    if hashed != stored_hash:
        raise ValueError("Invalid email or password.")
    
    return user_id


def get_user(user_id: int):
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, email, name, created_at FROM Users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    return dict(row) if row else None


def save_input_prediction(input_type: str, input_content: str, result: str, confidence_score: float, processed_text: str, user_id: int = None):
    conn = _get_connection()
    cursor = conn.cursor()
    created_at = datetime.utcnow().isoformat()
    cursor.execute(
        "INSERT INTO News_Input (user_id, input_type, input_content, created_at) VALUES (?, ?, ?, ?)",
        (user_id, input_type, input_content, created_at),
    )
    input_id = cursor.lastrowid
    cursor.execute(
        "INSERT INTO Predictions (input_id, user_id, result, confidence_score, processed_text, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (input_id, user_id, result, confidence_score, processed_text, created_at),
    )
    prediction_id = cursor.lastrowid
    conn.commit()
    return input_id, prediction_id


def save_manual_prediction(input_type: str, input_content: str, result: str, confidence_score: float, processed_text: str, user_id: int = None):
    return save_input_prediction(input_type, input_content, result, confidence_score, processed_text, user_id)


def get_history(user_id: int = None):
    conn = _get_connection()
    cursor = conn.cursor()
    
    if user_id:
        cursor.execute(
            """
            SELECT p.prediction_id, i.input_id, i.input_type, i.input_content, p.result, p.confidence_score,
                   p.processed_text, p.created_at
            FROM Predictions p
            JOIN News_Input i ON p.input_id = i.input_id
            WHERE p.user_id = ?
            ORDER BY p.created_at DESC
            """,
            (user_id,),
        )
    else:
        cursor.execute(
            """
            SELECT p.prediction_id, i.input_id, i.input_type, i.input_content, p.result, p.confidence_score,
                   p.processed_text, p.created_at
            FROM Predictions p
            JOIN News_Input i ON p.input_id = i.input_id
            ORDER BY p.created_at DESC
            """
        )
    
    rows = cursor.fetchall()
    history = []
    for row in rows:
        history.append(
            {
                "prediction_id": row["prediction_id"],
                "input_id": row["input_id"],
                "input_type": row["input_type"],
                "input_content": row["input_content"],
                "result": row["result"],
                "confidence_score": row["confidence_score"],
                "processed_text": row["processed_text"],
                "created_at": row["created_at"],
            }
        )
    return history

