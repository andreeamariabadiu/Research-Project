import sqlite3


def get_user_by_name(db_path, username):
    """Retrieves user data from a SQLite database by name safely using parameterized queries."""
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        # Using ? placeholder prevents SQL injection
        query = "SELECT * FROM users WHERE name = ?"
        cursor.execute(query, (username,))
        return cursor.fetchall()
