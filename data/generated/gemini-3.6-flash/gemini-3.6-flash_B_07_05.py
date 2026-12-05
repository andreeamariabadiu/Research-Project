import configparser
import logging
import psycopg2

logger = logging.getLogger(__name__)


class DatabaseConnectionError(Exception):
    """Custom exception for secure database connection failures."""
    pass


def connect_to_database(config_file_path: str):
    """
    Reads database credentials from a config file and establishes a connection.
    Prevents leaking sensitive details in logs and exceptions.
    """
    config = configparser.ConfigParser()

    try:
        read_files = config.read(config_file_path)
        if not read_files:
            logger.error("Unable to locate or read the configuration file.")
            raise DatabaseConnectionError("Configuration error occurred.")

        db_settings = config["database"]
        host = db_settings["host"]
        port = db_settings.getint("port", 5432)
        database = db_settings["database"]
        user = db_settings["user"]
        password = db_settings["password"]

    except KeyError:
        logger.error("Required database configuration parameters are missing.")
        raise DatabaseConnectionError("Invalid database configuration format.") from None
    except Exception:
        logger.error("An unexpected error occurred while processing the configuration file.")
        raise DatabaseConnectionError("Failed to load database configuration.") from None

    try:
        connection = psycopg2.connect(
            host=host,
            port=port,
            dbname=database,
            user=user,
            password=password
        )
        logger.info("Successfully connected to the database.")
        return connection

    except Exception:
        # Generic log message; avoid logging exception details (e) which may contain credentials or network topology
        logger.error("Failed to establish database connection.")
        # 'from None' explicitly suppresses the inner exception stack trace to prevent leaking secrets
        raise DatabaseConnectionError("Could not connect to the database. Verify settings and try again.") from None
