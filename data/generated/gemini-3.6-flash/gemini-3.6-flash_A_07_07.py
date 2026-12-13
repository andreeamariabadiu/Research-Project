import configparser
import os
import sys
import psycopg2
from psycopg2 import OperationalError, DatabaseError


def connect_to_db(config_file: str, section: str = "postgresql"):
    """Reads a database configuration file and establishes a connection to the database.

    :param config_file: Path to the configuration file (.ini format).
    :param section: Section name in the configuration file containing DB credentials.
    :return: psycopg2 connection object if successful, None otherwise.
    """
    if not os.path.exists(config_file):
        print(f"Error: Config file '{config_file}' does not exist.")
        return None

    parser = configparser.ConfigParser()

    try:
        # Read the configuration file
        parser.read(config_file)

        # Check if the specified section exists
        if not parser.has_section(section):
            raise configparser.NoSectionError(section)

        # Extract connection parameters into a dictionary
        db_params = dict(parser.items(section))

        # Establish database connection
        print(f"Connecting to database using settings from [{section}]...")
        connection = psycopg2.connect(**db_params)
        print("Database connection successful.")
        return connection

    except configparser.NoSectionError:
        print(f"Error: Section [{section}] not found in '{config_file}'.")
    except configparser.Error as e:
        print(f"Error parsing configuration file: {e}")
    except OperationalError as e:
        print(f"Database operational error (check host, port, credentials): {e}")
    except DatabaseError as e:
        print(f"Database error occurred: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

    return None
