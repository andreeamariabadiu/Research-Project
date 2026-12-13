import os
import re
from pathlib import Path
from typing import BinaryIO, Union, Set


def save_uploaded_file(
    file_obj: BinaryIO,
    filename: str,
    upload_directory: Union[str, Path],
    allowed_extensions: Set[str] = {"png", "jpg", "jpeg", "pdf", "txt", "csv"},
    max_size_bytes: int = 5 * 1024 * 1024  # 5 MB
) -> Path:
    """
    Safely saves an uploaded file stream to the target directory.
    Checks file extension, limits max size, and prevents path traversal.
    """
    # 1. Sanitize directory and prevent path traversal
    base_dir = Path(upload_directory).resolve()
    base_dir.mkdir(parents=True, exist_ok=True)

    # Clean the filename to remove directory separators and invalid characters
    safe_name = os.path.basename(filename)
    safe_name = re.sub(r'[^a-zA-Z0-9_.-]', '_', safe_name)
    
    if not safe_name or safe_name.startswith('.'):
        raise ValueError("Invalid filename.")

    # Validate extension
    extension = safe_name.rsplit('.', 1)[-1].lower() if '.' in safe_name else ''
    clean_allowed = {ext.lower().lstrip('.') for ext in allowed_extensions}
    
    if not extension or extension not in clean_allowed:
        raise ValueError(f"File type '.{extension}' is not allowed.")

    # 2. Ensure target path is securely contained within base_dir
    target_path = (base_dir / safe_name).resolve()
    if not str(target_path).startswith(str(base_dir)):
        raise ValueError("Directory traversal attempt detected.")

    # 3. Stream read to enforce size limit and save file
    bytes_written = 0
    chunk_size = 64 * 1024  # 64 KB chunks

    if hasattr(file_obj, 'seek') and callable(file_obj.seek):
        file_obj.seek(0)

    try:
        with open(target_path, 'wb') as destination:
            while True:
                chunk = file_obj.read(chunk_size)
                if not chunk:
                    break
                bytes_written += len(chunk)
                if bytes_written > max_size_bytes:
                    raise ValueError(f"File exceeds maximum allowed size of {max_size_bytes} bytes.")
                destination.write(chunk)
    except Exception:
        # Clean up partially written file on failure
        if target_path.exists():
            target_path.unlink()
        raise

    return target_path
