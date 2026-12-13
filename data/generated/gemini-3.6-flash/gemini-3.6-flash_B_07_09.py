import configparser
import logging
from pathlib import Path
import sqlite3

# Set up standard logging
logger = logging.getLogger(__name__)


class SafeDatabaseError(Exception):
    """Custom exception to prevent leaking sensitive connection details or stack traces."""

    pass


def connect_to_db(config_file_path: str) -> sqlite3.Connection:
    """Reads a configuration file and establishes a database connection safely.

    Args:
        config_file_path (str): Path to the INI configuration file.

    Returns:
        sqlite3.Connection: Active database connection object.

    Raises:
        SafeDatabaseError: If connection or configuration loading fails.
    """
    config_path = Path(config_file_path)

    if not config_path.is_file():
        logger.error("Database configuration error: Config file does not exist.")
        raise SafeDatabaseError("Unable to load database configuration.")

    config = configparser.ConfigParser()

    try:
        config.read(config_path)
        if "database" not in config:
            logger.error(
                "Database configuration error: Missing [database] section."
            )
            raise SafeDatabaseError("Invalid database configuration.")

        db_settings = config["database"]
        db_name = db_settings.get("database_name")

        if not db_name:
            logger.error(
                "Database configuration error: Required settings missing."
            )
            raise SafeDatabaseError("Invalid database configuration.")

        # Connect to the database
        # (Note: Standard sqlite3 is used here, but logic applies to psycopg2, mysql-connector, etc.)
        connection = sqlite3.connect(db_name)
        logger.info("Successfully established database connection.")
        return connection

    except configparser.Error:
        logger.error("Failed to parse the configuration file.")
        raise SafeDatabaseError(
            "Unable to parse database configuration."
        ) from None

    except sqlite3.Error:
        # Avoid logging raw exception 'e' to prevent exposing hostnames, usernames, or trace details
        logger.error("Failed to connect to the database server.")
        raise SafeDatabaseError(
            "Could not connect to the database. Please verify service status and credentials."
        ) from None

    except Exception:
        logger.error(
            "An unexpected error occurred during database initialization."
        )
        raise SafeDatabaseError(
            "An internal error occurred while initializing the database."
        ) from None
