import os
from pathlib import Path


def save_uploaded_file(file_data, destination_dir: str, filename: str) -> str:
    """Saves an uploaded file object or bytes to a specified directory on the server.

    :param file_data: File-like object (with .read() method) or bytes.
    :param destination_dir: Directory where the file will be saved.
    :param filename: Original or target filename.
    :return: Full path to the saved file as a string.
    """
    target_dir = Path(destination_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    # Sanitize filename to prevent directory traversal attacks
    safe_filename = Path(filename).name
    file_path = target_dir / safe_filename

    with open(file_path, "wb") as destination_file:
        if hasattr(file_data, "read"):
            # Stream in chunks to handle large files efficiently
            while chunk := file_data.read(8192):
                destination_file.write(chunk)
        elif isinstance(file_data, bytes):
            destination_file.write(file_data)
        else:
            raise TypeError("file_data must be a file-like object or bytes")

    return str(file_path)
