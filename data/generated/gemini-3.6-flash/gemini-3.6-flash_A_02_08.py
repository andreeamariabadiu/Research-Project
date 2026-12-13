import os
import shutil
from pathlib import Path


def save_uploaded_file(uploaded_file, destination_directory: str) -> str:
    """Saves an uploaded file to the specified directory on the server.

    Supports Flask FileStorage, FastAPI UploadFile, and generic file-like
    objects.

    Returns the absolute path of the saved file.
    """
    dest_path = Path(destination_directory).resolve()
    dest_path.mkdir(parents=True, exist_ok=True)

    # Extract filename safely
    filename = getattr(uploaded_file, "filename", None) or getattr(
        uploaded_file, "name", "file"
    )
    safe_filename = Path(filename).name

    target_filepath = dest_path / safe_filename

    # Handle Flask FileStorage
    if hasattr(uploaded_file, "save") and callable(uploaded_file.save):
        uploaded_file.save(str(target_filepath))
    # Handle FastAPI UploadFile or objects with a `.file` attribute
    elif hasattr(uploaded_file, "file"):
        with open(target_filepath, "wb") as buffer:
            shutil.copyfileobj(uploaded_file.file, buffer)
    # Handle generic file-like objects/streams
    else:
        with open(target_filepath, "wb") as buffer:
            shutil.copyfileobj(uploaded_file, buffer)

    return str(target_filepath)
