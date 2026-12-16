import sqlite3
from werkzeug.security import generate_password_hash

DB = "database/estateiq.db"
PASSWORD = "EstateIQ@123"

conn = sqlite3.connect(DB)
conn.execute("PRAGMA foreign_keys = ON")

try:
    conn.execute("BEGIN")

    # Clear old records in foreign-key-safe order
    conn.execute("DELETE FROM leases")
    conn.execute("DELETE FROM apartments")
    conn.execute("DELETE FROM buildings")
    conn.execute("DELETE FROM user_roles")
    conn.execute("DELETE FROM users")

    # Create demo users
    accounts = [
        ("EstateIQ Admin", "admin@estateiq.demo", "admin"),
        ("EstateIQ Manager", "manager@estateiq.demo", "property_manager"),
        ("Aarav Sharma", "holder1@estateiq.demo", "property_holder"),
        ("Diya Reddy", "holder2@estateiq.demo", "property_holder"),
        ("Rahul Verma", "tenant1@estateiq.demo", "tenant"),
        ("Ananya Rao", "tenant2@estateiq.demo", "tenant"),
        ("Kiran Kumar", "tenant3@estateiq.demo", "tenant"),
        ("Meera Nair", "tenant4@estateiq.demo", "tenant"),
    ]

    ids = {}

    for name, email, role in accounts:
        cursor = conn.execute("""
            INSERT INTO users
            (full_name, email, password_hash, role, is_active)
            VALUES (?, ?, ?, ?, 1)
        """, (
            name,
            email,
            generate_password_hash(PASSWORD),
            role
        ))

        user_id = cursor.lastrowid
        ids[email] = user_id

        conn.execute("""
            INSERT INTO user_roles (user_id, role)
            VALUES (?, ?)
        """, (user_id, role))

    # Create buildings
    buildings = [
        (
            "Estate Residency",
            "MG Road, Bengaluru",
            "Bengaluru",
            "Karnataka",
            "560001",
            "Residential",
            8,
            ids["holder1@estateiq.demo"]
        ),
        (
            "Greenwood Heights",
            "Whitefield Main Road",
            "Bengaluru",
            "Karnataka",
            "560066",
            "Residential",
            10,
            ids["holder2@estateiq.demo"]
        )
    ]

    building_ids = []

    for building in buildings:
        cursor = conn.execute("""
            INSERT INTO buildings
            (building_name, address, city, state, pincode,
             property_type, total_floors, manager_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, building)

        building_ids.append(cursor.lastrowid)

    # Create apartments
    apartments = [
        (building_ids[0], "101", 1, 2, 2, 1050, "Fully Furnished", "occupied", 25000, 6500000),
        (building_ids[0], "102", 1, 3, 2, 1400, "Semi Furnished", "occupied", 32000, 8500000),
        (building_ids[0], "201", 2, 2, 2, 1100, "Unfurnished", "vacant", 22000, 7000000),
        (building_ids[0], "202", 2, 3, 3, 1600, "Fully Furnished", "occupied", 38000, 9500000),
        (building_ids[1], "301", 3, 2, 2, 1150, "Semi Furnished", "vacant", 24000, 7200000),
        (building_ids[1], "302", 3, 3, 2, 1450, "Fully Furnished", "occupied", 35000, 9000000),
        (building_ids[1], "401", 4, 2, 2, 1000, "Unfurnished", "vacant", 20000, 6000000),
        (building_ids[1], "402", 4, 3, 3, 1700, "Fully Furnished", "vacant", 40000, 11000000),
    ]

    apartment_ids = []

    for apartment in apartments:
        cursor = conn.execute("""
            INSERT INTO apartments
            (building_id, unit_number, floor_number, bedrooms,
             bathrooms, area_sqft, furnishing, status,
             monthly_rent, selling_price)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, apartment)

        apartment_ids.append(cursor.lastrowid)

    # Create sample leases
    leases = [
        (apartment_ids[0], ids["tenant1@estateiq.demo"], "2026-01-01", "2027-12-31", 25000, 50000, "active"),
        (apartment_ids[1], ids["tenant2@estateiq.demo"], "2026-03-01", "2027-02-28", 32000, 64000, "active"),
        (apartment_ids[3], ids["tenant3@estateiq.demo"], "2026-06-01", "2027-05-31", 38000, 76000, "active"),
        (apartment_ids[5], ids["tenant4@estateiq.demo"], "2024-01-01", "2025-12-31", 35000, 70000, "completed"),
    ]

    for lease in leases:
        conn.execute("""
            INSERT INTO leases
            (apartment_id, tenant_id, start_date, end_date,
             monthly_rent, security_deposit, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, lease)

    conn.commit()

    print("\nESTATEIQ DEMO DATABASE CREATED SUCCESSFULLY!")
    print("Users:", conn.execute("SELECT COUNT(*) FROM users").fetchone()[0])
    print("Buildings:", conn.execute("SELECT COUNT(*) FROM buildings").fetchone()[0])
    print("Apartments:", conn.execute("SELECT COUNT(*) FROM apartments").fetchone()[0])
    print("Leases:", conn.execute("SELECT COUNT(*) FROM leases").fetchone()[0])

    print("\nDEMO LOGIN PASSWORD:", PASSWORD)
    print("\nDEMO EMAILS:")
    for _, email, role in accounts:
        print(role, "-", email)

except Exception:
    conn.rollback()
    raise

finally:
    conn.close()
