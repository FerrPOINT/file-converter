"""
Configuration settings for the Document Converter application.
"""
import os
from pathlib import Path
from typing import List

# Base directory
BASE_DIR = Path(__file__).parent.parent

# File storage settings
UPLOAD_DIR = BASE_DIR / "uploads"
CONVERTED_DIR = BASE_DIR / "converted"
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
FILE_LIFETIME_HOURS = 24

# Supported file types
SUPPORTED_EXTENSIONS = {
    # Microsoft Office
    ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    # Open Office
    ".odt",
    # PDF and text
    ".pdf", ".txt", ".csv", ".tsv", ".rtf",
    # Markup
    ".html", ".xml", ".md", ".rst", ".org",
    # Ebooks and email
    ".epub", ".eml", ".msg", ".p7s",
    # Images
    ".bmp", ".jpeg", ".jpg", ".png", ".tiff", ".heic"
}

# API settings
API_HOST = os.getenv("API_HOST", "localhost")
API_PORT = int(os.getenv("API_PORT", "8000"))
API_URL = f"http://{API_HOST}:{API_PORT}"

# Streamlit settings
STREAMLIT_HOST = os.getenv("STREAMLIT_HOST", "localhost")
STREAMLIT_PORT = int(os.getenv("STREAMLIT_PORT", "8501"))

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Create directories if they don't exist
UPLOAD_DIR.mkdir(exist_ok=True)
CONVERTED_DIR.mkdir(exist_ok=True)
