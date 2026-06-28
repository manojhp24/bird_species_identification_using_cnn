import os
import uuid
from flask import current_app
from utils.validators import is_allowed_extension, is_allowed_size

class UploadError(Exception):
    """Custom exception raised for image upload validation and system errors."""
    pass

def save_uploaded_file(file):
    """
    Validates the uploaded file for type and size constraints, generates a unique
    UUID-based filename, saves it to the configured upload folder, and returns the filename.
    
    Raises:
        UploadError: If validation fails or saving encounters a system error.
    """
    if not file or file.filename == '':
        raise UploadError("No file was selected.")

    # 1. Validate File Extension
    if not is_allowed_extension(file.filename):
        allowed_exts = ", ".join(sorted(current_app.config.get('ALLOWED_EXTENSIONS', {})))
        raise UploadError(f"Unsupported file type. Allowed formats: {allowed_exts}")

    # 2. Validate File Size
    max_size = current_app.config.get('MAX_CONTENT_LENGTH', 10 * 1024 * 1024)
    if not is_allowed_size(file, max_size):
        max_size_mb = max_size / (1024 * 1024)
        raise UploadError(f"File size exceeds the maximum limit of {max_size_mb:.0f}MB.")

    # 3. Create Upload Directory if it doesn't exist
    upload_dir = current_app.config.get('UPLOAD_FOLDER', 'static/uploads')
    if not os.path.exists(upload_dir):
        try:
            os.makedirs(upload_dir, exist_ok=True)
        except Exception as e:
            raise UploadError(f"Server error: Failed to initialize upload folder directory. {str(e)}")

    # 4. Generate unique filename using UUID and save file
    _, ext = os.path.splitext(file.filename)
    unique_filename = f"{uuid.uuid4().hex}{ext.lower()}"
    save_path = os.path.join(upload_dir, unique_filename)

    try:
        file.save(save_path)
    except Exception as e:
        raise UploadError(f"Failed to write file to storage: {str(e)}")

    return unique_filename
