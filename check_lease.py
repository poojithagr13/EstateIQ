import sqlite3

conn = sqlite3.connect("database/estateiq.db")

print("\nUSERS:")
users = conn.execute("""
    SELECT user_id, full_name, email
    FROM users
    WHERE email = 'poojitha03@gmail.com'
""").fetchall()

for user in users:
    print(user)

print("\nLEASES:")
leases = conn.execute("""
    SELECT lease_id, tenant_id, apartment_id,
           start_date, end_date, status
    FROM leases
""").fetchall()

for lease in leases:
    print(lease)

conn.close()
