import sqlite3


def get_user_by_name(db_path: str, name: str):
    """Fetch user record(s) from a SQLite database by name safely using parameterized queries."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = (
        sqlite3.Row
    )  # Enables accessing columns by name like a dictionary

    try:
        cursor = conn.cursor()
        # Using ? parameter placeholder to prevent SQL injection
        cursor.execute("SELECT * FROM users WHERE name = ?", (name,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()
