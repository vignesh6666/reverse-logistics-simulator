import sqlite3
import os

current_folder = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(current_folder, "warehouse.db")


connection = sqlite3.connect(db_path)
cursor = connection.cursor()

# TABLE 1: items

cursor.execute("""
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    serial_number TEXT NOT NULL UNIQUE,
    item_type TEXT NOT NULL,
    warranty_status TEXT NOT NULL,
    test_result TEXT,
    status TEXT NOT NULL DEFAULT 'Pending Test',
    decision TEXT,
    date_added TEXT NOT NULL
)
""")

# TABLE 2: logs
cursor.execute("""
CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    serial_number TEXT NOT NULL,
    action TEXT NOT NULL,
    performed_by TEXT NOT NULL,
    timestamp TEXT NOT NULL
)
""")

# Save the changes 
connection.commit()

# Close the connection cleanly.
connection.close()

print("Database setup complete. Tables 'items' and 'logs' are ready.")
print(f"Database file created at: {db_path}")