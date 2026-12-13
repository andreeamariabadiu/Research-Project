import sqlite3


def get_user_by_name(db_path: str, name: str):
    """Fetch user data from a SQLite database by name.

    Returns a dictionary of the user's row, or None if not found.
    """
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE name = ?", (name,))
        row = cursor.fetchone()
        return dict(row) if row else None
