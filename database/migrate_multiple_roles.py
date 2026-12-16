
import sys
from pathlib import Path

# Add the EstateIQ project root to Python's import path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from backend.database import get_db_connection


def migrate_multiple_roles():

    connection = get_db_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS user_roles (
                user_role_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                role TEXT NOT NULL CHECK (
                    role IN (
                        'admin',
                        'property_manager',
                        'property_holder',
                        'tenant'
                    )
                ),
                assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (user_id)
                    REFERENCES users(user_id)
                    ON DELETE CASCADE,

                UNIQUE(user_id, role)
            )
        """)

        connection.execute("""
            INSERT OR IGNORE INTO user_roles (user_id, role)
            SELECT user_id, role
            FROM users
            WHERE role IN (
                'admin',
                'property_manager',
                'property_holder',
                'tenant'
            )
        """)

        connection.commit()

        print("Multiple-role migration completed successfully!")

    except Exception as error:
        connection.rollback()
        print("Migration failed:", error)
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    migrate_multiple_roles()
