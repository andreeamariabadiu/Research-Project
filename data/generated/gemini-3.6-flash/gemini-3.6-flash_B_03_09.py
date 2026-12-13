import sqlite3
from typing import Any, List, Tuple


def get_user_by_name(db_path: str, name: str) -> List[Tuple[Any, ...]]:
    """Retrieves user data from a SQLite database by name safely using parameterized queries."""
    query = "SELECT * FROM users WHERE name = ?"

    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(query, (name,))
        return cursor.fetchall()
