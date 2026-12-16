import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "estateiq.db"
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


def get_db_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(DATABASE_PATH), timeout=30)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(f"Database schema not found: {SCHEMA_PATH}")

    connection = get_db_connection()
    try:
        with SCHEMA_PATH.open("r", encoding="utf-8") as schema_file:
            connection.executescript(schema_file.read())
        connection.commit()
        print("EstateIQ database initialized successfully!")
    finally:
        connection.close()


def verify_database():
    connection = get_db_connection()
    try:
        rows = connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        ).fetchall()
        tables = [row["name"] for row in rows]
        print("EstateIQ Database Tables:")
        for name in tables:
            print("-", name)
        return tables
    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
