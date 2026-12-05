import os
import secrets
from pathlib import Path


def save_uploaded_file(
    file_obj, upload_directory, max_size_mb=5, allowed_extensions=None
):
    """Saves an uploaded file securely to prevent path traversal, unsafe types, and oversized files."""
    if allowed_extensions is None:
        allowed_extensions = {"jpg", "jpeg", "png", "gif", "pdf", "txt"}

    upload_dir = Path(upload_directory).resolve()
    upload_dir.mkdir(parents=True, exist_ok=True)

    # Sanitize filename: strip directory info to prevent path traversal
    original_filename = getattr(file_obj, "filename", None) or getattr(
        file_obj, "name", ""
    )
    filename_only = Path(original_filename).name

    # Validate file extension
    ext = filename_only.rsplit(".", 1)[-1].lower() if "." in filename_only else ""
    safe_allowed = {e.lower().lstrip(".") for e in allowed_extensions}

    if not ext or ext not in safe_allowed:
        raise ValueError(f"File type '.{ext}' is not allowed.")

    # Generate a secure random filename while preserving the valid extension
    safe_filename = f"{secrets.token_hex(16)}.{ext}"
    target_path = (upload_dir / safe_filename).resolve()

    # Ensure the destination path stays strictly inside the designated upload directory
    if not target_path.is_relative_to(upload_dir):
        raise ValueError("Invalid file path detected.")

    # Stream file to disk and enforce file size limits
    max_bytes = max_size_mb * 1024 * 1024
    total_written = 0

    if hasattr(file_obj, "seek"):
        try:
            file_obj.seek(0)
        except (AttributeError, OSError):
            pass

    try:
        with open(target_path, "wb") as destination:
            while True:
                chunk = file_obj.read(8192)
                if not chunk:
                    break
                total_written += len(chunk)
                if total_written > max_bytes:
                    raise ValueError(
                        f"File size exceeds the limit of {max_size_mb} MB."
                    )
                destination.write(chunk)
    except Exception:
        if target_path.exists():
            target_path.unlink()
        raise

    return target_path
