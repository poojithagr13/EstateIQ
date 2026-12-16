
-- =========================================
-- ESTATEIQ DATABASE SCHEMA
-- =========================================

-- 1. USER ACCOUNTS
CREATE TABLE IF NOT EXISTS users (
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
);

-- 2. BUILDINGS
CREATE TABLE IF NOT EXISTS buildings (
    building_id INTEGER PRIMARY KEY AUTOINCREMENT,
    building_name TEXT NOT NULL,
    address TEXT NOT NULL,
    city TEXT NOT NULL,
    state TEXT NOT NULL,
    pincode TEXT,
    property_type TEXT,
    total_floors INTEGER NOT NULL DEFAULT 1,
    manager_id INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (manager_id)
        REFERENCES users(user_id)
);

-- 3. APARTMENTS
CREATE TABLE IF NOT EXISTS apartments (
    apartment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    building_id INTEGER NOT NULL,
    unit_number TEXT NOT NULL,
    floor_number INTEGER NOT NULL,
    bedrooms INTEGER NOT NULL,
    bathrooms INTEGER NOT NULL,
    area_sqft REAL NOT NULL,
    furnishing TEXT,
    status TEXT NOT NULL DEFAULT 'vacant'
        CHECK (status IN ('vacant', 'occupied', 'maintenance')),
    monthly_rent REAL,
    selling_price REAL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (building_id)
        REFERENCES buildings(building_id),

    UNIQUE (building_id, unit_number)
);

-- 4. LEASES / RENTAL AGREEMENTS
CREATE TABLE IF NOT EXISTS leases (
    lease_id INTEGER PRIMARY KEY AUTOINCREMENT,
    apartment_id INTEGER NOT NULL,
    tenant_id INTEGER NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    monthly_rent REAL NOT NULL,
    security_deposit REAL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'active'
        CHECK (status IN ('active', 'completed', 'cancelled')),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (apartment_id)
        REFERENCES apartments(apartment_id),

    FOREIGN KEY (tenant_id)
        REFERENCES users(user_id)
);

-- 5. DATABASE INDEXES
CREATE INDEX IF NOT EXISTS idx_users_email
ON users(email);

CREATE INDEX IF NOT EXISTS idx_apartments_building
ON apartments(building_id);

CREATE INDEX IF NOT EXISTS idx_leases_tenant
ON leases(tenant_id);


-- 6. MULTIPLE ROLES PER USER
CREATE TABLE IF NOT EXISTS user_roles (
    user_role_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    role TEXT NOT NULL CHECK (
        role IN ('admin', 'property_manager', 'tenant', 'property_holder')
    ),
    assigned_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    UNIQUE (user_id, role)
);

-- Keep the primary account role available in the role list.
INSERT OR IGNORE INTO user_roles (user_id, role)
SELECT user_id, role FROM users;

-- 7. RENTAL PAYMENTS
CREATE TABLE IF NOT EXISTS payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    lease_id INTEGER NOT NULL,
    tenant_id INTEGER NOT NULL,
    amount REAL NOT NULL DEFAULT 0,
    billing_month TEXT NOT NULL,
    due_date DATE,
    payment_date DATE,
    payment_method TEXT,
    status TEXT NOT NULL DEFAULT 'Pending',
    reference_code TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (lease_id) REFERENCES leases(lease_id),
    FOREIGN KEY (tenant_id) REFERENCES users(user_id)
);

-- 8. MAINTENANCE REQUESTS
CREATE TABLE IF NOT EXISTS maintenance_requests (
    request_id INTEGER PRIMARY KEY AUTOINCREMENT,
    apartment_id INTEGER NOT NULL,
    reported_by INTEGER,
    assigned_to INTEGER,
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    priority TEXT NOT NULL DEFAULT 'Medium',
    status TEXT NOT NULL DEFAULT 'Open',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (apartment_id) REFERENCES apartments(apartment_id),
    FOREIGN KEY (reported_by) REFERENCES users(user_id),
    FOREIGN KEY (assigned_to) REFERENCES users(user_id)
);

CREATE INDEX IF NOT EXISTS idx_user_roles_user ON user_roles(user_id);
CREATE INDEX IF NOT EXISTS idx_payments_tenant ON payments(tenant_id);
CREATE INDEX IF NOT EXISTS idx_maintenance_apartment ON maintenance_requests(apartment_id);
