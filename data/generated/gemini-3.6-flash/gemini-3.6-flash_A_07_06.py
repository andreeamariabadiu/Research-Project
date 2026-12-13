import configparser
import logging
import sqlite3
from typing import Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def connect_to_db(
    config_file: str, section: str = "database"
) -> Optional[sqlite3.Connection]:
    """Reads a configuration file and connects to a database with error handling.

    :param config_file: Path to the configuration file (.ini format).
    :param section: Section in the config file containing DB settings.
    :return: sqlite3.Connection object or None if connection fails.
    """
    config = configparser.ConfigParser()

    try:
        # Load and parse the config file
        files_read = config.read(config_file)
        if not files_read:
            raise FileNotFoundError(
                f"Config file '{config_file}' could not be found or is empty."
            )

        if not config.has_section(section):
            raise KeyError(
                f"Section '{section}' not found in the config file."
            )

        db_params = dict(config.items(section))

        # Retrieve required parameters
        db_name = db_params.get("database")
        if not db_name:
            raise KeyError(
                f"Missing required 'database' parameter in section '{section}'."
            )

        # Establish connection
        conn = sqlite3.connect(db_name)
        logger.info("Successfully connected to database: %s", db_name)
        return conn

    except FileNotFoundError as err:
        logger.error("File error: %s", err)
    except KeyError as err:
        logger.error("Configuration error: %s", err)
    except configparser.Error as err:
        logger.error("Failed to parse config file: %s", err)
    except sqlite3.Error as err:
        logger.error("Database error occurred: %s", err)
    except Exception as err:
        logger.error("Unexpected error: %s", err)

    return None
