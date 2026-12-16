import sqlite3

connection = sqlite3.connect("database/estateiq.db")

user = connection.execute(
    "SELECT user_id FROM users WHERE email = ?",
    ("admin@estateiq.demo",)
).fetchone()

if user:
    roles = ["admin", "property_manager", "property_holder", "tenant"]

    connection.executemany(
        "INSERT OR IGNORE INTO user_roles (user_id, role) VALUES (?, ?)",
        [(user[0], role) for role in roles]
    )

    connection.commit()

    print("SUCCESS! DEMO ADMIN ROLES:")
    for row in connection.execute(
        "SELECT role FROM user_roles WHERE user_id = ? ORDER BY role",
        (user[0],)
    ):
        print("-", row[0])
else:
    print("ERROR: Demo admin account not found.")

connection.close()
