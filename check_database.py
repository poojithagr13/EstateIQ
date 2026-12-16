import sqlite3

conn = sqlite3.connect("database/estateiq.db")

tables = conn.execute("""
    SELECT name FROM sqlite_master
    WHERE type = 'table'
""").fetchall()

print("FOREIGN KEY RELATIONSHIPS:")

for table in tables:
    name = table[0]
    print("\nTABLE:", name)
    foreign_keys = conn.execute(
        f'PRAGMA foreign_key_list("{name}")'
    ).fetchall()

    for key in foreign_keys:
        print(key)

conn.close()
