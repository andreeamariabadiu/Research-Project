import os
import re
from pathlib import Path
from typing import BinaryIO, Set, Union


def save_uploaded_file(
    file_stream: BinaryIO,
    filename: str,
    upload_directory: Union[str, Path],
    allowed_extensions: Set[str] = {
        ".jpg",
        ".jpeg",
        ".png",
        ".gif",
        ".pdf",
        ".txt",
    },
    max_size_bytes: int = 5 * 1024 * 1024,  # 5 MB default
) -> Path:
    """Saves an uploaded file safely, enforcing size limits, extension whitelisting,

    and preventing path traversal attacks.
    """
    upload_path = Path(upload_directory).resolve()
    upload_path.mkdir(parents=True, exist_ok=True)

    # 1. Validate file extension
    ext = Path(filename).suffix.lower()
    if not ext or ext not in {e.lower() for e in allowed_extensions}:
        raise ValueError(f"Invalid or disallowed file extension: '{ext}'")

    # 2. Sanitize filename (strip directory paths and restricted characters)
    stem = Path(filename).stem
    safe_stem = re.sub(r"[^a-zA-Z0-9_\-]", "_", stem).strip("_")
    if not safe_stem:
        safe_stem = "file"

    safe_filename = f"{safe_stem}{ext}"
    target_path = (upload_path / safe_filename).resolve()

    # Prevent directory traversal
    if not str(target_path).startswith(str(upload_path)):
        raise ValueError("Invalid target path detected (directory traversal).")

    # Prevent overwriting existing files by appending a counter if needed
    counter = 1
    while target_path.exists():
        target_path = (
            upload_path / f"{safe_stem}_{counter}{ext}"
        ).resolve()
        counter += 1

    # 3. Save file and enforce size limits in chunks
    bytes_written = 0
    chunk_size = 8192

    try:
        file_stream.seek(0)
    except (AttributeError, io.UnsupportedOperation):
        pass

    try:
        with open(target_path, "wb") as out_file:
            while True:
                chunk = file_stream.read(chunk_size)
                if not chunk:
                    break
                bytes_written += len(chunk)
                if bytes_written > max_size_bytes:
                    raise ValueError(
                        f"File size exceeds the limit of {max_size_bytes} bytes."
                    )
                out_file.write(chunk)
    except Exception:
        # Clean up partial file on failure
        if target_path.exists():
            target_path.unlink()
        raise

    return target_path
