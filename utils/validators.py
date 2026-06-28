import os
from flask import current_app

def is_allowed_extension(filename):
    """
    Verify if the filename has an allowed extension defined in the configuration.
    """
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in current_app.config.get('ALLOWED_EXTENSIONS', set())

def is_allowed_size(file_stream, max_size):
    """
    Verify if the file stream's content size is within the max_size boundary in bytes.
    Resets the file stream pointer back to 0 so the file is readable afterwards.
    """
    file_stream.seek(0, os.SEEK_END)
    size = file_stream.tell()
    file_stream.seek(0)  # Crucial: Reset file pointer to the beginning
    return size <= max_size
