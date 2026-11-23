import sqlite3
from typing import Any, List, Tuple


def get_user_by_name(db_path: str, name: str) -> List[Tuple[Any, ...]]:
    """Retrieve user data from a SQLite database safely using parameterized queries."""
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        # Using placeholder (?) prevents SQL injection
        cursor.execute("SELECT * FROM users WHERE name = ?", (name,))
        return cursor.fetchall()
