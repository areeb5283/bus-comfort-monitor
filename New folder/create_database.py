import sqlite3
from datetime import datetime

# Create database connection
conn = sqlite3.connect('bus_monitor.db')
cursor = conn.cursor()

# Create tables
print("Creating tables...")

# Drivers table
cursor.execute('''
CREATE TABLE IF NOT EXISTS drivers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    license_number TEXT UNIQUE NOT NULL,
    phone TEXT,
    email TEXT,
    experience_years INTEGER,
    join_date DATE,
    status TEXT DEFAULT 'active'
)
''')

# Conductors table
cursor.execute('''
CREATE TABLE IF NOT EXISTS conductors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    employee_id TEXT UNIQUE NOT NULL,
    phone TEXT,
    email TEXT,
    join_date DATE,
    status TEXT DEFAULT 'active'
)
''')

# Buses table
cursor.execute('''
CREATE TABLE IF NOT EXISTS buses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    registration_number TEXT UNIQUE NOT NULL,
    bus_type TEXT NOT NULL,
    puc_expiry DATE,
    fitness_expiry DATE,
    status TEXT DEFAULT 'active',
    driver_id INTEGER,
    conductor_id INTEGER,
    FOREIGN KEY (driver_id) REFERENCES drivers(id),
    FOREIGN KEY (conductor_id) REFERENCES conductors(id)
)
''')

# Maintenance Records table
cursor.execute('''
CREATE TABLE IF NOT EXISTS maintenance_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bus_id INTEGER NOT NULL,
    maintenance_type TEXT NOT NULL,
    description TEXT,
    date DATE NOT NULL,
    cost REAL,
    status TEXT DEFAULT 'completed',
    FOREIGN KEY (bus_id) REFERENCES buses(id) ON DELETE CASCADE
)
''')

# Comfort Metrics table
cursor.execute('''
CREATE TABLE IF NOT EXISTS comfort_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bus_id INTEGER NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    temperature REAL,
    humidity REAL,
    noise_level REAL,
    cleanliness_rating INTEGER,
    passenger_count INTEGER,
    FOREIGN KEY (bus_id) REFERENCES buses(id) ON DELETE CASCADE
)
''')

print("Tables created successfully!")

# Insert sample data
print("\nInserting sample data...")

# Insert drivers
drivers_data = [
    ('John Doe', 'DL001', '9876543210', 'john.doe@buscompany.com', 5, '2020-01-15', 'active'),
    ('Alice Roy', 'DL002', '9876543211', 'alice.roy@buscompany.com', 8, '2018-03-20', 'active'),
    ('Michael Roy', 'DL003', '9876543212', 'michael.roy@buscompany.com', 6, '2019-07-10', 'active'),
    ('Sarah Johnson', 'DL004', '9876543213', 'sarah.j@buscompany.com', 4, '2021-02-05', 'active'),
    ('David Lee', 'DL005', '9876543214', 'david.lee@buscompany.com', 7, '2019-09-12', 'active')
]

cursor.executemany('''
    INSERT INTO drivers (name, license_number, phone, email, experience_years, join_date, status)
    VALUES (?, ?, ?, ?, ?, ?, ?)
''', drivers_data)

print(f"Inserted {len(drivers_data)} drivers")

# Insert conductors
conductors_data = [
    ('Rahul Sharma', 'C001', '9876543220', 'rahul.sharma@buscompany.com', '2020-02-01', 'active'),
    ('Bob Kumar', 'C002', '9876543221', 'bob.kumar@buscompany.com', '2019-05-15', 'active'),
    ('Samir Khan', 'C003', '9876543222', 'samir.khan@buscompany.com', '2021-01-20', 'active'),
    ('Priya Singh', 'C004', '9876543223', 'priya.singh@buscompany.com', '2020-08-10', 'active'),
    ('Amit Patel', 'C005', '9876543224', 'amit.patel@buscompany.com', '2021-03-15', 'active')
]

cursor.executemany('''
    INSERT INTO conductors (name, employee_id, phone, email, join_date, status)
    VALUES (?, ?, ?, ?, ?, ?)
''', conductors_data)

print(f"Inserted {len(conductors_data)} conductors")

# Insert buses
buses_data = [
    ('7924/DH', 'Tata Marcopolo', '2025-11-12', '2026-01-20', 'active', 1, 1),
    ('7901/XY', 'Volvo 9700', '2025-11-18', '2026-01-25', 'active', 2, 2),
    ('7855/AB', 'Ashok Leyland', '2025-11-20', '2026-01-28', 'active', 3, 3),
    ('7800/CD', 'Tata Marcopolo', '2025-12-05', '2026-02-15', 'active', 4, 4),
    ('7777/EF', 'BharatBenz', '2025-11-25', '2026-01-30', 'maintenance', 5, 5)
]

cursor.executemany('''
    INSERT INTO buses (registration_number, bus_type, puc_expiry, fitness_expiry, status, driver_id, conductor_id)
    VALUES (?, ?, ?, ?, ?, ?, ?)
''', buses_data)

print(f"Inserted {len(buses_data)} buses")

# Insert maintenance records
maintenance_data = [
    (1, 'Engine Service', 'Regular engine oil change and filter replacement', '2025-09-15', 5500.00, 'completed'),
    (1, 'Tire Replacement', 'Replaced front two tires', '2025-08-20', 12000.00, 'completed'),
    (2, 'AC Service', 'Air conditioning system cleaning and gas refill', '2025-09-25', 8000.00, 'completed'),
    (3, 'Brake Inspection', 'Brake pad replacement and system check', '2025-09-10', 6500.00, 'completed'),
    (5, 'Suspension Repair', 'Rear suspension system overhaul', '2025-10-01', 15000.00, 'in_progress'),
    (2, 'Body Work', 'Minor dent repair and repainting', '2025-09-05', 9000.00, 'completed')
]

cursor.executemany('''
    INSERT INTO maintenance_records (bus_id, maintenance_type, description, date, cost, status)
    VALUES (?, ?, ?, ?, ?, ?)
''', maintenance_data)

print(f"Inserted {len(maintenance_data)} maintenance records")

# Insert comfort metrics (recent data for monitoring)
comfort_data = [
    (1, '2025-10-08 08:30:00', 24.5, 65.0, 72.0, 4, 35),
    (1, '2025-10-08 12:00:00', 26.8, 68.0, 75.0, 4, 42),
    (2, '2025-10-08 09:00:00', 23.2, 62.0, 70.0, 5, 38),
    (2, '2025-10-08 13:30:00', 25.5, 66.0, 73.0, 5, 45),
    (3, '2025-10-08 10:15:00', 25.0, 64.0, 74.0, 4, 40),
    (3, '2025-10-08 14:00:00', 27.0, 70.0, 76.0, 3, 48),
    (4, '2025-10-08 11:00:00', 24.0, 63.0, 71.0, 5, 32),
    (1, '2025-10-07 09:00:00', 23.8, 64.0, 71.0, 4, 36),
    (2, '2025-10-07 10:30:00', 24.5, 65.0, 72.0, 5, 40),
    (3, '2025-10-07 11:45:00', 26.0, 67.0, 74.0, 4, 44)
]

cursor.executemany('''
    INSERT INTO comfort_metrics (bus_id, timestamp, temperature, humidity, noise_level, cleanliness_rating, passenger_count)
    VALUES (?, ?, ?, ?, ?, ?, ?)
''', comfort_data)

print(f"Inserted {len(comfort_data)} comfort metrics")

# Commit changes
conn.commit()

# Display summary
print("\n" + "="*50)
print("DATABASE CREATED SUCCESSFULLY!")
print("="*50)

# Show table counts
cursor.execute("SELECT COUNT(*) FROM drivers")
print(f"\nDrivers: {cursor.fetchone()[0]} records")

cursor.execute("SELECT COUNT(*) FROM conductors")
print(f"Conductors: {cursor.fetchone()[0]} records")

cursor.execute("SELECT COUNT(*) FROM buses")
print(f"Buses: {cursor.fetchone()[0]} records")

cursor.execute("SELECT COUNT(*) FROM maintenance_records")
print(f"Maintenance Records: {cursor.fetchone()[0]} records")

cursor.execute("SELECT COUNT(*) FROM comfort_metrics")
print(f"Comfort Metrics: {cursor.fetchone()[0]} records")

# Show sample query
print("\n" + "="*50)
print("SAMPLE DATA - Buses with Drivers and Conductors:")
print("="*50)

cursor.execute('''
    SELECT 
        b.registration_number,
        b.bus_type,
        b.status,
        d.name as driver_name,
        c.name as conductor_name,
        b.puc_expiry,
        b.fitness_expiry
    FROM buses b
    LEFT JOIN drivers d ON b.driver_id = d.id
    LEFT JOIN conductors c ON b.conductor_id = c.id
''')

for row in cursor.fetchall():
    print(f"\nBus: {row[0]}")
    print(f"  Type: {row[1]}")
    print(f"  Status: {row[2]}")
    print(f"  Driver: {row[3]}")
    print(f"  Conductor: {row[4]}")
    print(f"  PUC Expiry: {row[5]}")
    print(f"  Fitness Expiry: {row[6]}")

# Close connection
conn.close()

print("\n" + "="*50)
print("Database file 'bus_monitor.db' created successfully!")
print("You can now use this database with the Flask backend.")
print("="*50)