import configparser
import logging
from typing import Optional
import psycopg2

logger = logging.getLogger("db_connector")


class DatabaseConnectionError(Exception):
    """Custom exception raised for database errors without leaking sensitive details."""

    pass


def connect_from_config(
    config_file_path: str, section: str = "database"
) -> psycopg2.extensions.connection:
    """Reads database configuration from a file and returns a connection object.

    Suppresses sensitive information from logs and exception messages.
    """
    config = configparser.ConfigParser()

    try:
        parsed_files = config.read(config_file_path)
        if not parsed_files:
            logger.error("Configuration file could not be read.")
            raise DatabaseConnectionError(
                "Unable to load configuration: File not found or unreadable."
            )

        if not config.has_section(section):
            logger.error(
                "Configuration section '%s' missing from config file.", section
            )
            raise DatabaseConnectionError(
                "Unable to load configuration: Invalid section."
            )

        host = config.get(section, "host", fallback="localhost")
        port = config.getint(section, "port", fallback=5432)
        dbname = config.get(section, "dbname", fallback=None)
        user = config.get(section, "user", fallback=None)
        password = config.get(section, "password", fallback=None)

        if not all([dbname, user, password]):
            logger.error("Configuration is missing required database credentials.")
            raise DatabaseConnectionError(
                "Unable to load configuration: Missing required fields."
            )

    except configparser.Error:
        logger.error("Failed to parse configuration file.")
        raise DatabaseConnectionError(
            "Configuration error: File format is invalid."
        ) from None
    except DatabaseConnectionError:
        raise
    except Exception:
        logger.error("An unexpected error occurred while reading configuration.")
        raise DatabaseConnectionError(
            "Configuration error: Unexpected error."
        ) from None

    try:
        connection = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=10,
        )
        logger.info(
            "Successfully connected to database '%s' at '%s:%s'.", dbname, host, port
        )
        return connection

    except psycopg2.Error:
        # Do not log or attach the original exception (exc_info/from e)
        # to prevent leaking connection parameters or passwords present in the driver stack
        logger.error(
            "Database connection failed for database '%s' at '%s:%s'.",
            dbname,
            host,
            port,
        )
        raise DatabaseConnectionError(
            "Failed to connect to the database. Verify network access and credentials."
        ) from None
    except Exception:
        logger.error("An unexpected error occurred during database connection.")
        raise DatabaseConnectionError(
            "An unexpected error occurred while establishing connection."
        ) from None
