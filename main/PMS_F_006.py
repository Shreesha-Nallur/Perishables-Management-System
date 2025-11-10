import mysql.connector
import random
import time
import uuid
from datetime import datetime

RFID_ENABLED = True

def get_db_connection():
    return mysql.connector.connect(
        host='127.0.0.1',
        user='perishables_management',
        password='SoftwareEngineering',
        database='SE_DB',
        port=3306
    )

def simulate_rfid_scan():
    print("\n[RFID SCAN] Initializing RFID scanner...")
    time.sleep(random.uniform(0.5, 1.0))
    scanned_data = [
        {"product_name": "Organic Green Tea", "quantity": 10},
        {"product_name": "Premium Coffee Beans", "quantity": 5},
        {"product_name": "Pasta Penne", "quantity": 8},
    ]
    print(f"[RFID SCAN] Detected {len(scanned_data)} items.")
    return scanned_data

def manual_stock_entry():
    print("\n[MANUAL MODE] Enter stock data manually.")
    items = []
    while True:
        product_name = input("Enter product name (or press Enter to finish): ").strip()
        if not product_name:
            break
        try:
            quantity = int(input("Enter quantity: "))
            items.append({"product_name": product_name, "quantity": quantity})
        except ValueError:
            print("Invalid quantity. Please enter a number.")
    return items

def update_inventory(scanned_items):
    print("\n--- Updating Inventory ---")
    connection = get_db_connection()
    cursor = connection.cursor()
    updated_count = 0
    try:
        for item in scanned_items:
            product_name = item["product_name"]
            quantity = int(item["quantity"])
            cursor.execute("SELECT `Stock` FROM products WHERE `Prod Name` = %s", (product_name,))
            result = cursor.fetchone()
            if not result:
                print(f"⚠ Product '{product_name}' not found in database.")
                continue
            current_stock = result[0] or 0
            new_stock = current_stock + quantity
            cursor.execute("UPDATE products SET `Stock` = %s WHERE `Prod Name` = %s", (new_stock, product_name))
            updated_count += 1
            print(f"Updated '{product_name}' → +{quantity} units (New Stock: {new_stock})")
        connection.commit()
        transaction_id = f"STOCK-UPD-{str(uuid.uuid4().hex)[:8].upper()}"
        print(f"\nInventory update complete. Transaction ID: {transaction_id}")
        print(f"Total products updated: {updated_count}")
        return transaction_id
    except mysql.connector.Error as e:
        print(f"Database error: {e}")
        connection.rollback()
    finally:
        cursor.close()
        connection.close()

def perform_stock_count():
    print("\n=== Automatic Stock Count Process Started ===")
    print(f"Mode: {'RFID Scanning' if RFID_ENABLED else 'Manual Entry'}")
    try:
        if RFID_ENABLED:
            scanned_items = simulate_rfid_scan()
        else:
            scanned_items = manual_stock_entry()
        if not scanned_items:
            print("No items found to update.")
            return
        transaction_id = update_inventory(scanned_items)
        print("\n--- Stock Count Summary ---")
        print(f"Timestamp: {datetime.now().isoformat()}")
        print(f"Mode Used: {'RFID' if RFID_ENABLED else 'Manual'}")
        print(f"Items Processed: {len(scanned_items)}")
        print(f"Transaction ID: {transaction_id}")
        print("\n=== Process Completed Successfully ===")
    except Exception as e:
        print(f"ERROR: An unexpected issue occurred: {e}")

if __name__ == "__main__":
    perform_stock_count()
