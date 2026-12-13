import sqlite3
from typing import Any, Dict, List


def get_user_by_name(db_path: str, name: str) -> List[Dict[str, Any]]:
    """Retrieves user data from a SQLite database safely using parameterized queries to prevent SQL injection."""
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # The '?' placeholder ensures the input is parameterized, preventing SQL injection
        query = "SELECT * FROM users WHERE name = ?"
        cursor.execute(query, (name,))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]
