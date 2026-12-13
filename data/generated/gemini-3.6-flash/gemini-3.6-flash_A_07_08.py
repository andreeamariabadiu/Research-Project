import configparser
import os
from typing import Optional
import psycopg2
from psycopg2 import DatabaseError, OperationalError


def connect_to_database(
    config_path: str, section: str = "postgresql"
) -> Optional[psycopg2.extensions.connection]:
    """Reads database configuration from an INI file and establishes a connection.

    :param config_path: Path to the configuration file.
    :param section: Section in the config file containing database parameters.
    :return: psycopg2 connection object if successful, None otherwise.
    """
    if not os.path.exists(config_path):
        print(f"Error: Configuration file '{config_path}' does not exist.")
        return None

    parser = configparser.ConfigParser()

    try:
        parser.read(config_path)

        if not parser.has_section(section):
            raise configparser.NoSectionError(section)

        # Retrieve connection parameters as a dictionary
        db_params = dict(parser.items(section))

        print("Connecting to the database...")
        connection = psycopg2.connect(**db_params)
        print("Database connection successfully established.")
        return connection

    except configparser.NoSectionError:
        print(
            f"Config Error: Section '{section}' was not found in '{config_path}'."
        )
    except configparser.Error as err:
        print(f"Config Error: Failed to parse '{config_path}'. Details: {err}")
    except OperationalError as err:
        print(
            f"Database Connection Error: Could not connect to host/database. Details: {err}"
        )
    except DatabaseError as err:
        print(f"Database Error: {err}")
    except Exception as err:
        print(f"An unexpected error occurred: {err}")

    return None
