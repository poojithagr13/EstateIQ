
import sqlite3
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database location
DATABASE_PATH = BASE_DIR / "database" / "estateiq.db"

def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    schema_path = BASE_DIR / "database" / "schema.sql"

    connection = get_db_connection()

    with open(schema_path, "r", encoding="utf-8") as schema_file:
        connection.executescript(schema_file.read())

    connection.close()

    print("EstateIQ database initialized successfully!")


if __name__ == "__main__":
    initialize_database()
def verify_database():
    connection = get_db_connection()

    tables = connection.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()

    print("EstateIQ Database Tables:")

    for table in tables:
        print("-", table["name"])

    connection.close()