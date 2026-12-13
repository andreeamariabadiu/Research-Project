import os
from pathlib import Path
from typing import Union


def save_uploaded_file(uploaded_file, target_directory: Union[str, Path]) -> str:
    """Saves an uploaded file object (compatible with Flask, FastAPI, or Django)

    to the specified server directory safely.
    """
    target_dir = Path(target_directory)
    target_dir.mkdir(parents=True, exist_ok=True)

    # Extract filename safely
    filename = getattr(uploaded_file, "filename", None) or getattr(
        uploaded_file, "name", "uploaded_file"
    )
    safe_filename = Path(filename).name

    destination_path = target_dir / safe_filename

    # Handle Flask FileStorage object
    if hasattr(uploaded_file, "save"):
        uploaded_file.save(destination_path)
    # Handle FastAPI / Starlette UploadFile object
    elif hasattr(uploaded_file, "file"):
        with open(destination_path, "wb") as buffer:
            buffer.write(uploaded_file.file.read())
    # Handle Django UploadedFile or general binary stream
    elif hasattr(uploaded_file, "read"):
        with open(destination_path, "wb") as buffer:
            content = uploaded_file.read()
            buffer.write(content if isinstance(content, bytes) else content.encode())
    else:
        raise ValueError("Unsupported file object type.")

    return str(destination_path)
