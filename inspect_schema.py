import sqlite3

conn = sqlite3.connect("database/estateiq.db")

for table in ["users", "user_roles", "buildings", "apartments", "leases"]:
    print("\n==========", table, "==========")
    for column in conn.execute(f'PRAGMA table_info("{table}")'):
        print(column)

conn.close()
