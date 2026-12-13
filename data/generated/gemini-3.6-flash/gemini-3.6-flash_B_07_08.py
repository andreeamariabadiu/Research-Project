import configparser
import logging
import os
import psycopg2

logger = logging.getLogger(__name__)


def connect_to_db(config_file_path: str):
    """Reads a configuration file and connects to a PostgreSQL database.

    Ensures no sensitive information (passwords, connection strings, or full stack traces)
    is leaked in logs or error messages.
    """
    if not os.path.exists(config_file_path):
        logger.error("Configuration file not found.")
        raise FileNotFoundError("Configuration file not found.")

    config = configparser.ConfigParser()

    try:
        config.read(config_file_path)
        db_config = config["database"]

        host = db_config.get("host")
        port = db_config.get("port", "5432")
        dbname = db_config.get("dbname")
        user = db_config.get("user")
        password = db_config.get("password")

        if not all([host, dbname, user, password]):
            logger.error("Configuration missing required database parameters.")
            raise ValueError(
                "Invalid configuration: Missing required database parameters."
            )

    except KeyError:
        logger.error("Configuration file missing 'database' section.")
        raise ValueError("Invalid configuration file structure.") from None
    except Exception:
        logger.error("Failed to parse configuration file.")
        raise ValueError("Error reading configuration file.") from None

    try:
        connection = psycopg2.connect(
            host=host, port=port, dbname=dbname, user=user, password=password
        )
        logger.info(
            f"Successfully connected to database '{dbname}' on host '{host}'."
        )
        return connection

    except psycopg2.Error:
        # Log a generic error without exposing credentials or internal driver details
        logger.error(
            f"Database connection attempt failed for database '{dbname}' on host '{host}'."
        )
        # Suppress exception context ('from None') to prevent stack trace leaks of sensitive variables
        raise RuntimeError(
            "Could not connect to the database. Please verify network access and credentials."
        ) from None
