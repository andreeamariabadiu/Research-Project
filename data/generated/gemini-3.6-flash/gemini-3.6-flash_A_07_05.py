import configparser
import logging
import psycopg2
from psycopg2 import OperationalError


def connect_to_db(config_file="config.ini", section="postgresql"):
    """Reads database configuration from a file and establishes a connection.

    :param config_file: Path to the configuration file.
    :param section: Section in the config file containing DB parameters.
    :return: psycopg2 connection object or None if connection fails.
    """
    config = configparser.ConfigParser()

    try:
        # Load configuration file
        read_files = config.read(config_file)
        if not read_files:
            raise FileNotFoundError(
                f"Configuration file '{config_file}' not found or empty."
            )

        if not config.has_section(section):
            raise KeyError(
                f"Section '{section}' missing from '{config_file}'."
            )

        # Retrieve database parameters
        db_params = dict(config.items(section))

        # Establish connection
        connection = psycopg2.connect(**db_params)
        logging.info("Database connection successfully established.")
        return connection

    except FileNotFoundError as err:
        logging.error(f"File Error: {err}")
    except KeyError as err:
        logging.error(f"Config Error: {err}")
    except OperationalError as err:
        logging.error(f"Database Connection Error: {err}")
    except Exception as err:
        logging.error(f"An unexpected error occurred: {err}")

    return None
