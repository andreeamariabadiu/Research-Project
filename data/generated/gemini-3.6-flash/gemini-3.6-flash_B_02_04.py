import os
import re
from pathlib import Path


def save_uploaded_file(
    file_obj,
    destination_dir,
    allowed_extensions=None,
    max_size_bytes=5 * 1024 * 1024,
):
    """Saves an uploaded file securely.

    :param file_obj: File-like object with a 'filename' attribute and 'read'
    method.
    :param destination_dir: Target directory path to save the file.
    :param allowed_extensions: Set/list of allowed file extensions (e.g.,
    {'png', 'jpg', 'pdf'}).
    :param max_size_bytes: Maximum allowed file size in bytes (default 5MB).
    :return: Path string to the saved file.
    """
    if allowed_extensions is None:
        allowed_extensions = {"png", "jpg", "jpeg", "gif", "pdf", "txt"}

    # Normalize extensions to lowercase without leading dots
    allowed_extensions = {ext.lower().lstrip(".") for ext in allowed_extensions}

    # 1. Sanitize filename to prevent Path Traversal attacks
    raw_filename = getattr(file_obj, "filename", "")
    filename = os.path.basename(raw_filename)  # Remove any directory paths
    filename = re.sub(
        r"[^a-zA-Z0-9_.-]", "_", filename
    )  # Keep only safe characters

    if not filename or filename.startswith("."):
        raise ValueError("Invalid filename.")

    # 2. Check file extension
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in allowed_extensions:
        raise ValueError(
            f"File extension '.{ext}' is not allowed. Allowed extensions: {', '.join(allowed_extensions)}"
        )

    # 3. Securely resolve target path and verify it stays inside destination_dir
    dest_path = Path(destination_dir).resolve()
    dest_path.mkdir(parents=True, exist_ok=True)

    target_file_path = (dest_path / filename).resolve()

    if not str(target_file_path).startswith(str(dest_path)):
        raise ValueError("Directory traversal attempt detected.")

    # 4. Save file in chunks to limit size and memory usage
    written_bytes = 0
    chunk_size = 64 * 1024  # 64 KB chunks

    try:
        with open(target_file_path, "wb") as out_file:
            while True:
                chunk = file_obj.read(chunk_size)
                if not chunk:
                    break
                written_bytes += len(chunk)
                if written_bytes > max_size_bytes:
                    raise ValueError(
                        f"File size exceeds the limit of {max_size_bytes} bytes."
                    )
                out_file.write(chunk)
    except Exception:
        # Clean up partially written file on failure
        if target_file_path.exists():
            target_file_path.unlink()
        raise

    return str(target_file_path)
