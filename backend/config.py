
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class Config:
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "estateiq-development-key-change-before-deployment"
    )

    DATABASE_PATH = BASE_DIR / "database" / "estateiq.db"

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
