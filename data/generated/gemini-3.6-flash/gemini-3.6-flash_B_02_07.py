import os
import re
from pathlib import Path
from typing import BinaryIO, Set


def save_uploaded_file(
    file_stream: BinaryIO,
    filename: str,
    upload_folder: str,
    max_size_mb: float = 10.0,
    allowed_extensions: Set[str] = {"png", "jpg", "jpeg", "gif", "pdf", "txt"},
) -> str:
    """Safely saves an uploaded file stream to a destination folder.

    Args:
        file_stream: Binary stream of the uploaded file (e.g., file.stream or
          open file).
        filename: Original filename of the uploaded file.
        upload_folder: Path to the directory where the file should be saved.
        max_size_mb: Maximum allowed file size in megabytes.
        allowed_extensions: Set of allowed file extensions (without dots).

    Returns:
        str: Absolute path to the saved file.

    Raises:
        ValueError: If file type, size, or path is invalid or unsafe.
    """
    # 1. Sanitize filename and prevent path traversal
    clean_filename = os.path.basename(filename)
    clean_filename = re.sub(r"[^a-zA-Z0-9_.-]", "_", clean_filename)

    if not clean_filename or clean_filename.startswith("."):
        raise ValueError("Invalid or unsafe filename.")

    # 2. Validate file extension
    if "." not in clean_filename:
        raise ValueError("File must have an extension.")

    ext = clean_filename.rsplit(".", 1)[-1].lower()
    allowed_exts = {e.lower().lstrip(".") for e in allowed_extensions}
    if ext not in allowed_exts:
        raise ValueError(f"File extension '.{ext}' is not allowed.")

    # 3. Resolve target directory and enforce strict path bounds
    dest_dir = Path(upload_folder).resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)

    target_path = (dest_dir / clean_filename).resolve()

    # Ensure the resolved target path stays within the intended directory
    try:
        target_path.relative_to(dest_dir)
    except ValueError:
        raise ValueError("Path traversal attempt detected.")

    # 4. Write stream to disk while enforcing max file size limit
    max_bytes = int(max_size_mb * 1024 * 1024)
    bytes_written = 0
    chunk_size = 64 * 1024  # 64 KB chunks

    try:
        with open(target_path, "wb") as dst:
            while True:
                chunk = file_stream.read(chunk_size)
                if not chunk:
                    break
                bytes_written += len(chunk)
                if bytes_written > max_bytes:
                    raise ValueError(
                        f"File size exceeds the limit of {max_size_mb} MB."
                    )
                dst.write(chunk)
    except Exception:
        # Clean up partially written file if an error occurs
        if target_path.exists():
            target_path.unlink()
        raise

    return str(target_path)
