import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "estateiq.db"
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


# Add columns to older databases without deleting or replacing existing records.
MIGRATIONS = {
    "buildings": {
        "building_name": "TEXT",
        "address": "TEXT",
        "city": "TEXT",
        "state": "TEXT",
        "pincode": "TEXT",
        "property_type": "TEXT",
        "total_floors": "INTEGER",
        "manager_id": "INTEGER",
        "created_at": "TEXT",
    },
    "apartments": {
        "building_id": "INTEGER",
        "unit_number": "TEXT",
        "floor_number": "INTEGER",
        "bedrooms": "INTEGER",
        "bathrooms": "INTEGER",
        "area_sqft": "REAL",
        "furnishing": "TEXT",
        "status": "TEXT",
        "monthly_rent": "REAL",
        "selling_price": "REAL",
        "created_at": "TEXT",
    },
    "leases": {
        "apartment_id": "INTEGER",
        "tenant_id": "INTEGER",
        "start_date": "TEXT",
        "end_date": "TEXT",
        "monthly_rent": "REAL",
        "security_deposit": "REAL",
        "status": "TEXT",
        "created_at": "TEXT",
    },
    "payments": {
        "lease_id": "INTEGER",
        "tenant_id": "INTEGER",
        "amount": "REAL",
        "billing_month": "TEXT",
        "due_date": "TEXT",
        "payment_date": "TEXT",
        "payment_method": "TEXT",
        "status": "TEXT",
        "reference_code": "TEXT",
        "created_at": "TEXT",
    },
    "maintenance_requests": {
        "apartment_id": "INTEGER",
        "reported_by": "INTEGER",
        "assigned_to": "INTEGER",
        "category": "TEXT",
        "description": "TEXT",
        "priority": "TEXT",
        "status": "TEXT",
        "created_at": "TEXT",
    },
}


def get_db_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(DATABASE_PATH), timeout=30)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _migrate_existing_tables(connection):
    for table_name, columns in MIGRATIONS.items():
        existing = {
            row["name"]
            for row in connection.execute(
                f"PRAGMA table_info({table_name})"
            ).fetchall()
        }

        for column_name, column_type in columns.items():
            if column_name not in existing:
                connection.execute(
                    f"ALTER TABLE {table_name} "
                    f"ADD COLUMN {column_name} {column_type}"
                )

    # Give legacy rows safe display defaults where newer screens expect values.
    connection.execute(
        "UPDATE payments SET billing_month = '' WHERE billing_month IS NULL"
    )
    connection.execute(
        "UPDATE payments SET status = 'Pending' WHERE status IS NULL"
    )
    connection.execute(
        "UPDATE maintenance_requests SET category = '' WHERE category IS NULL"
    )
    connection.execute(
        "UPDATE maintenance_requests SET description = '' WHERE description IS NULL"
    )
    connection.execute(
        "UPDATE maintenance_requests SET priority = 'Medium' WHERE priority IS NULL"
    )
    connection.execute(
        "UPDATE maintenance_requests SET status = 'Open' WHERE status IS NULL"
    )


def initialize_database():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(f"Database schema not found: {SCHEMA_PATH}")

    connection = get_db_connection()
    try:
        with SCHEMA_PATH.open("r", encoding="utf-8") as schema_file:
            connection.executescript(schema_file.read())

        _migrate_existing_tables(connection)
        connection.commit()
        print("EstateIQ database initialized and compatibility-checked.")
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
