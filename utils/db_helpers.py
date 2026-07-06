import sqlite3
import os
from datetime import datetime


current_folder = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(current_folder, "..", "database", "warehouse.db")


def get_connection():
    return sqlite3.connect(db_path)


def write_log(serial_number, action, performed_by="Vignesh"):
    connection = get_connection()
    cursor = connection.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO logs (serial_number, action, performed_by, timestamp) VALUES (?, ?, ?, ?)",
        (serial_number, action, performed_by, timestamp)
    )
    connection.commit()
    connection.close()


def add_item(serial_number, item_type, warranty_status):
    connection = get_connection()
    cursor = connection.cursor()
    date_added = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        cursor.execute(
            """INSERT INTO items (serial_number, item_type, warranty_status, status, date_added)
               VALUES (?, ?, ?, 'Pending Test', ?)""",
            (serial_number, item_type, warranty_status, date_added)
        )
        connection.commit()
        connection.close()

        write_log(serial_number, f"Item added ({item_type}, {warranty_status})")
        return True, f"Item {serial_number} added successfully."

    except sqlite3.IntegrityError:
        connection.close()
        write_log(serial_number, "Duplicate entry attempt rejected")
        return False, f"Item {serial_number} already exists. Duplicate rejected."


def record_test_result(serial_number, test_result):
    from logic.rules_engine import decide_outcome
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "SELECT item_type, warranty_status FROM items WHERE serial_number = ?",
        (serial_number,)
    )
    row = cursor.fetchone()
    if row is None:
        connection.close()
        return False, f"No item found with serial number {serial_number}."
    item_type, warranty_status = row

    decision = decide_outcome(item_type, warranty_status, test_result)
    if decision == "Review":
        new_status = "Flagged for Review"
    else:
        new_status = "Closed"

    cursor.execute(
        """UPDATE items
           SET test_result = ?, decision = ?, status = ?
           WHERE serial_number = ?""",
        (test_result, decision, new_status, serial_number)
    )

    connection.commit()
    connection.close()

    write_log(serial_number, f"Test result recorded: {test_result} -> Decision: {decision}")

    return True, f"Item {serial_number} processed. Decision: {decision}"


def get_all_items():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM items")
    rows = cursor.fetchall()
    connection.close()
    return rows


def get_flagged_items():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM items WHERE status = 'Flagged for Review'")
    rows = cursor.fetchall()
    connection.close()
    return rows


def get_all_logs():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM logs ORDER BY id DESC")
    rows = cursor.fetchall()
    connection.close()
    return rows