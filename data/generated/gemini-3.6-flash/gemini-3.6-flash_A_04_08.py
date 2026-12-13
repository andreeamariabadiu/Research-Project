import hashlib
import os
import sqlite3


def init_db(db_path="users.db"):
    """Initialize the database table for users if it doesn't exist."""
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash BLOB NOT NULL,
                salt BLOB NOT NULL
            )
        """
        )
        conn.commit()


def create_user(username, password, db_path="users.db"):
    """
    Securely hashes the password using PBKDF2 with a salt
    and stores the user credentials in an SQLite database.
    """
    init_db(db_path)

    # Generate a secure 16-byte random salt
    salt = os.urandom(16)

    # Hash the password using PBKDF2 HMAC SHA-256 with 100,000 iterations
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, 100_000
    )

    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
                (username, password_hash, salt),
            )
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            raise ValueError(f"Username '{username}' already exists.")
