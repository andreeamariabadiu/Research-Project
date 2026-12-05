import sqlite3


def get_user_by_name(db_path: str, username: str):
    """Retrieve user data safely from a SQLite database by username."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Parameterized query using '?' prevents SQL injection
    query = "SELECT * FROM users WHERE name = ?"
    cursor.execute(query, (username,))

    result = cursor.fetchall()
    conn.close()

    return result
