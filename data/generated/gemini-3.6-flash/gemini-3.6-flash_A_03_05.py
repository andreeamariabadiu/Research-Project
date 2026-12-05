import sqlite3


def get_user_by_name(db_path, name):
    """Retrieve user data from a SQLite database by name.

    Args:
        db_path (str): Path to the SQLite database file.
        name (str): Name of the user to search for.

    Returns:
        dict: A dictionary containing user data if found, else None.
    """
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE name = ?", (name,))
        row = cursor.fetchone()
        return dict(row) if row else None
