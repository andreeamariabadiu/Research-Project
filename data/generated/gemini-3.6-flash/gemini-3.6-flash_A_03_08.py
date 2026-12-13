import sqlite3


def get_user_by_name(db_path: str, name: str) -> list[dict]:
    """Fetch user data from a SQLite database by name using parameterized query."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT * FROM users WHERE name = ?", (name,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()
