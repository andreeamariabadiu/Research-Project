import sqlite3


def get_user_by_name(db_path, name):
    """Retrieve user data from a SQLite database by user name.

    Returns a list of dictionaries representing matching user records.
    """
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE name = ?", (name,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
