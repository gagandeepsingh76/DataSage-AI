import os
import re
from typing import Tuple
from app.core.config import settings

ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls"}

def sanitize_filename(filename: str) -> str:
    # Remove any directory path components
    basename = os.path.basename(filename)
    # Sanitize characters to avoid path traversal or unsafe characters
    clean_name = re.sub(r"[^a-zA-Z0-9_.-]", "_", basename)
    return clean_name or "uploaded_dataset.csv"

def validate_file_upload(filename: str, content_length: int) -> Tuple[bool, str]:
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return False, f"Unsupported file type '{ext}'. Allowed extensions are: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
    
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if content_length > max_bytes:
        return False, f"File size exceeds the maximum allowed limit of {settings.MAX_UPLOAD_MB} MB."
        
    return True, ""
