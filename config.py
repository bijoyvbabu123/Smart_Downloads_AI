import os
from pathlib import Path

# Base Paths
USER_HOME = Path.home()
DOWNLOADS_DIR = USER_HOME / "Downloads"

# Category Directory under Downloads
CATEGORIES_DIR = DOWNLOADS_DIR / "_CATEGORIES_"

# Default Directories
CHROMA_DB_DIR = CATEGORIES_DIR / "_chroma_db_data"
UNKNOWN_DIR = CATEGORIES_DIR / "unknown"

# Allowed file extensions for reading
READABLE_EXTENSIONS = {'.pdf', '.txt', '.doc', '.docx'}
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif'}
