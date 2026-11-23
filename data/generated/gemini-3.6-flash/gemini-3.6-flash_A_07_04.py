import configparser
import logging
import psycopg2
from psycopg2 import DatabaseError, OperationalError

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)


def connect_to_db(config_file: str, section: str = "postgresql"):
    """Reads a configuration file and returns a database connection object.

    :param config_file: Path to the configuration .ini file.
    :param section: Section name in the configuration file.
    :return: psycopg2 connection object or None if connection fails.
    """
    config = configparser.ConfigParser()

    try:
        # Load the configuration file
        read_files = config.read(config_file)
        if not read_files:
            raise FileNotFoundError(
                f"Configuration file '{config_file}' not found."
            )

        if not config.has_section(section):
            raise ValueError(
                f"Section '{section}' not found in '{config_file}'."
            )

        # Parse configuration parameters into a dictionary
        db_params = dict(config.items(section))

        # Establish database connection
        logging.info(f"Connecting to the database using section: '{section}'...")
        connection = psycopg2.connect(**db_params)
        logging.info("Database connection established successfully.")

        return connection

    except FileNotFoundError as err:
        logging.error(f"File Error: {err}")
    except ValueError as err:
        logging.error(f"Configuration Error: {err}")
    except OperationalError as err:
        logging.error(f"Database Operational Error (e.g., bad credentials or host unreachable): {err}")
    except DatabaseError as err:
        logging.error(f"Database Error: {err}")
    except Exception as err:
        logging.error(f"Unexpected error: {err}")

    return None
