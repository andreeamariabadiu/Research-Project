import sqlite3


def get_user_by_name(db_path: str, name: str) -> dict | None:
    """Retrieves user data from a SQLite database by the user's name.

    Args:
        db_path: Path to the SQLite database file.
        name: Name of the user to search for.

    Returns:
        A dictionary containing the user's data, or None if not found.
    """
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE name = ?", (name,))
        row = cursor.fetchone()
        return dict(row) if row else None
