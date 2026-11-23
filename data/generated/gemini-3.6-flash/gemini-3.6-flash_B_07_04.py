import configparser
import logging
import os
import psycopg2

logger = logging.getLogger(__name__)


def connect_to_db(config_file_path: str):
    """Reads a database configuration file and establishes a database connection.

    Prevents leaking sensitive info (passwords, connection strings, stack
    traces) in logs or exception messages.
    """
    if not os.path.isfile(config_file_path):
        logger.error("Database configuration file is missing.")
        raise FileNotFoundError("Configuration file not found.")

    config = configparser.ConfigParser()

    try:
        config.read(config_file_path)
        db_settings = config["database"]

        host = db_settings["host"]
        port = db_settings.getint("port", 5432)
        dbname = db_settings["dbname"]
        user = db_settings["user"]
        password = db_settings["password"]
    except Exception:
        logger.error("Failed to parse configuration file.")
        raise ValueError(
            "Invalid or missing database configuration settings."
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
            "Database connection established successfully to host '%s'.", host
        )
        return connection
    except Exception:
        # Avoid logging raw exception details as they may contain DSN or credentials.
        # Use 'from None' to prevent stack trace chaining that leaks sensitive context.
        logger.error(
            "Failed to connect to database '%s' at host '%s'.", dbname, host
        )
        raise RuntimeError(
            "Database connection error. Please verify network access and credentials."
        ) from None
