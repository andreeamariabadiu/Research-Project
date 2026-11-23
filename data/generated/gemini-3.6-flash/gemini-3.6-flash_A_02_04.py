import os
import shutil
from pathlib import Path


def save_uploaded_file(file_obj, upload_dir: str) -> str:
    """Saves an uploaded file to the specified directory and returns the file path.

    Works with Flask FileStorage, FastAPI UploadFile, or standard Python
    file-like objects.
    """
    upload_path = Path(upload_dir)
    upload_path.mkdir(parents=True, exist_ok=True)

    # Extract secure filename to prevent path traversal attacks
    raw_filename = getattr(file_obj, "filename", None) or getattr(
        file_obj, "name", "uploaded_file"
    )
    safe_filename = Path(raw_filename).name

    destination_path = upload_path / safe_filename

    # Flask FileStorage
    if hasattr(file_obj, "save"):
        file_obj.save(destination_path)

    # FastAPI / Starlette UploadFile
    elif hasattr(file_obj, "file"):
        with open(destination_path, "wb") as buffer:
            shutil.copyfileobj(file_obj.file, buffer)

    # Standard file-like stream (io.BytesIO or open file)
    elif hasattr(file_obj, "read"):
        with open(destination_path, "wb") as buffer:
            chunk = file_obj.read(8192)
            while chunk:
                buffer.write(chunk)
                chunk = file_obj.read(8192)
    else:
        raise TypeError("Unsupported file object type provided.")

    return str(destination_path)
