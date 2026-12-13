import os
import re
from pathlib import Path


def save_uploaded_file(
    file_stream,
    original_filename: str,
    upload_dir: str,
    allowed_extensions: set = {"png", "jpg", "jpeg", "gif", "pdf", "txt"},
    max_size_bytes: int = 5 * 1024 * 1024,  # 5 MB
) -> Path:
    """Saves an uploaded file securely to the specified directory.

    :param file_stream: A file-like object with a .read(chunk_size) method.
    :param original_filename: The original name of the uploaded file.
    :param upload_dir: The directory where the file should be saved.
    :param allowed_extensions: Set of permitted file extensions (lowercase).
    :param max_size_bytes: Maximum allowed file size in bytes.
    :return: Path object pointing to the saved file.
    """
    # 1. Prevent path traversal by keeping only the basename and sanitizing characters
    filename = os.path.basename(original_filename)
    filename = re.sub(r"[^a-zA-Z0-9_.-]", "_", filename)

    if not filename or filename.startswith("."):
        raise ValueError("Invalid or unsafe filename.")

    # 2. Check file extension
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in allowed_extensions:
        raise ValueError(f"File type '.{ext}' is not permitted.")

    # 3. Ensure the destination directory exists and resolves safely
    target_dir = Path(upload_dir).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)

    destination_path = (target_dir / filename).resolve()

    # Double-check that destination stays strictly inside target_dir
    if target_dir not in destination_path.parents:
        raise ValueError("Path traversal attempt detected.")

    # 4. Write file in chunks and enforce size limit
    bytes_written = 0
    chunk_size = 8192

    try:
        with open(destination_path, "wb") as out_file:
            while True:
                chunk = file_stream.read(chunk_size)
                if not chunk:
                    break
                bytes_written += len(chunk)
                if bytes_written > max_size_bytes:
                    raise ValueError(
                        f"File size exceeds limit of {max_size_bytes} bytes."
                    )
                out_file.write(chunk)
    except Exception:
        # Clean up partial file if write fails or exceeds limit
        if destination_path.exists():
            destination_path.unlink()
        raise

    return destination_path
