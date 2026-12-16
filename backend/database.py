
import sqlite3
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database location
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "estateiq.db"

# Schema location
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


def get_db_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        str(DATABASE_PATH),
        timeout=30
    )

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"Database schema not found: {SCHEMA_PATH}"
        )

    connection = get_db_connection()

    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as schema_file:
            connection.executescript(schema_file.read())

        connection.commit()

        print("EstateIQ database initialized successfully!")

        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
            """
        ).fetchall()

        print("Available database tables:")

        for table in tables:
            print("-", table["name"])

    finally:
        connection.close()


def verify_database():
    connection = get_db_connection()

    try:
        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
            """
        ).fetchall()

        print("EstateIQ Database Tables:")

        for table in tables:
            print("-", table["name"])

        return [table["name"] for table in tables]

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
