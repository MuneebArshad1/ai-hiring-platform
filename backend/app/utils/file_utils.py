import os
from pathlib import Path

TEMP_DIR = Path(os.getenv("TEMP_UPLOAD_DIR", "./temp"))


def ensure_temp_dir() -> Path:
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    return TEMP_DIR
