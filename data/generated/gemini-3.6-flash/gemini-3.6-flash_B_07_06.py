import configparser
import logging
import psycopg2

logger = logging.getLogger(__name__)


def connect_to_db(config_file_path: str):
    """Reads database configuration from a file and establishes a connection.

    Suppresses sensitive details (passwords, host info, raw stack traces) in error
    handling.
    """
    config = configparser.ConfigParser()

    try:
        read_files = config.read(config_file_path)
        if not read_files:
            logger.error("Config file could not be found or read.")
            raise RuntimeError(
                "Failed to load database configuration: File not found."
            )

        # Extract parameters from config file
        db_params = {
            "dbname": config.get("database", "dbname"),
            "user": config.get("database", "user"),
            "password": config.get("database", "password"),
            "host": config.get("database", "host", fallback="localhost"),
            "port": config.getint("database", "port", fallback=5432),
        }
    except (configparser.Error, KeyError, ValueError) as e:
        logger.error("Invalid configuration format or missing required keys.")
        raise RuntimeError(
            "Failed to load database configuration: Invalid configuration format."
        ) from None

    try:
        connection = psycopg2.connect(**db_params)
        logger.info("Successfully established database connection.")
        return connection
    except psycopg2.Error:
        # Avoid logging the exception object directly as it may contain connection details/credentials
        logger.error("Database connection attempt failed.")
        raise RuntimeError(
            "Could not connect to the database. Please verify network access and credentials."
        ) from None
