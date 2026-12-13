import configparser
import logging
import sys
from typing import Any, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)


def connect_to_database(
    config_file: str = "config.ini", section: str = "database"
) -> Optional[Any]:
    """Reads database credentials from a config file and establishes a connection.

    Supports PostgreSQL (psycopg2), MySQL (mysql.connector), or SQLite (sqlite3).
    """
    config = configparser.ConfigParser()

    try:
        # Check if config file exists and read it
        files_read = config.read(config_file)
        if not files_read:
            raise FileNotFoundError(f"Config file '{config_file}' not found.")

        if not config.has_section(section):
            raise configparser.NoSectionError(
                f"Section [{section}] missing in '{config_file}'."
            )

        db_params = dict(config.items(section))
        db_type = db_params.pop("type", "postgresql").lower()

        # Connect based on database type
        if db_type == "postgresql":
            import psycopg2

            connection = psycopg2.connect(**db_params)
        elif db_type == "mysql":
            import mysql.connector

            connection = mysql.connector.connect(**db_params)
        elif db_type == "sqlite":
            import sqlite3

            db_name = db_params.get("database", "database.db")
            connection = sqlite3.connect(db_name)
        else:
            raise ValueError(f"Unsupported database type: '{db_type}'")

        logging.info(f"Successfully connected to the {db_type} database.")
        return connection

    except FileNotFoundError as fnf_err:
        logging.error(f"File Error: {fnf_err}")
    except configparser.Error as cfg_err:
        logging.error(f"Configuration Error: {cfg_err}")
    except ImportError as imp_err:
        logging.error(f"Missing required driver module: {imp_err}")
    except Exception as err:
        logging.error(f"Failed to connect to the database: {err}")

    return None
