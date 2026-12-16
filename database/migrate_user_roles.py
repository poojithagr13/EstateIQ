
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "database" / "estateiq.db"

connection = sqlite3.connect(DATABASE_PATH)

try:
    connection.execute("PRAGMA foreign_keys = OFF")
    connection.execute("BEGIN")

    connection.execute("""
        CREATE TABLE users_new (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'tenant'
                CHECK (
                    role IN (
                        'admin',
                        'property_manager',
                        'tenant',
                        'property_holder'
                    )
                ),
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.execute("""
        INSERT INTO users_new (
            user_id,
            full_name,
            email,
            password_hash,
            role,
            is_active,
            created_at
        )
        SELECT
            user_id,
            full_name,
            email,
            password_hash,
            role,
            is_active,
            created_at
        FROM users
    """)

    connection.execute("DROP TABLE users")
    connection.execute("ALTER TABLE users_new RENAME TO users")

    connection.execute("""
        CREATE INDEX IF NOT EXISTS idx_users_email
        ON users(email)
    """)

    connection.commit()

    connection.execute("PRAGMA foreign_keys = ON")

    print("User role migration completed successfully!")

    violations = connection.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    if violations:
        print("Warning: Foreign key issues found:", violations)
    else:
        print("Foreign key check passed!")

except Exception as error:
    connection.rollback()
    print("Migration failed:", error)

finally:
    connection.close()