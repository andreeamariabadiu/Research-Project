import os
from werkzeug.utils import secure_filename


def save_uploaded_file(file_obj, upload_folder):
    """Saves an uploaded file safely to the specified folder on the server.

    :param file_obj: The file object received from the upload request (e.g.,
    Flask's request.files['file']).
    :param upload_folder: Directory path where the file should be saved.
    :return: Full path to the saved file.
    """
    os.makedirs(upload_folder, exist_ok=True)

    filename = secure_filename(file_obj.filename)
    if not filename:
        raise ValueError("Invalid filename.")

    file_path = os.path.join(upload_folder, filename)
    file_obj.save(file_path)

    return file_path
