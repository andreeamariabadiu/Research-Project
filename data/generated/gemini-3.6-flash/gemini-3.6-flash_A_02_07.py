import os
from pathlib import Path
import shutil


def save_uploaded_file(uploaded_file, destination_directory: str) -> str:
    """Saves an uploaded file to the specified server directory safely.

    Works with Flask, FastAPI, Django, and standard file streams.
    """
    dest_dir = Path(destination_directory)
    dest_dir.mkdir(parents=True, exist_ok=True)

    # Sanitize filename to prevent path traversal attacks
    filename = getattr(uploaded_file, "filename", "uploaded_file")
    safe_filename = os.path.basename(filename)
    file_path = dest_dir / safe_filename

    # Save logic handling different python web framework file types
    if hasattr(uploaded_file, "save"):
        # Flask FileStorage
        uploaded_file.save(str(file_path))
    elif hasattr(uploaded_file, "file"):
        # FastAPI / Starlette UploadFile
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(uploaded_file.file, buffer)
    elif hasattr(uploaded_file, "chunks"):
        # Django UploadedFile
        with open(file_path, "wb") as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)
    else:
        # Standard file-like stream
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(uploaded_file, buffer)

    return str(file_path)
