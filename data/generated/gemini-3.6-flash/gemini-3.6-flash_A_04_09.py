import hashlib
import os
import sqlite3


def create_user(username, password, db_path="users.db"):
    """Creates a new user and securely stores their hashed password in an SQLite database."""
    # Generate a random salt
    salt = os.urandom(32)

    # Hash the password using PBKDF2 with SHA-256
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, 100000
    )

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Ensure the users table exists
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

    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
            (username, password_hash, salt),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        # Username already exists
        return False
    finally:
        conn.close()
