import mysql.connector
from datetime import datetime
import os
import time
import random
import uuid

# --- Configuration ---
# Master switch to enable or disable ERP synchronization
ERP_INTEGRATION_ENABLED = True

def sync_with_erp_api(po_data):
    """
    MOCK FUNCTION: Simulates sending a Purchase Order to an ERP system.
    In a real-world scenario, this would be an HTTP POST request to an API endpoint.
    """
    po_number = po_data.get('po_number')
    print("\nAttempting to sync with ERP system...")
    print(f"[ERP SIMULATION] Sending {po_number} to ERP...")
    
    # Simulate network delay
    time.sleep(random.uniform(0.5, 1.5))
    
    # Simulate a success/failure response
    if random.random() > 0.05: # 95% success rate
        print("[ERP SIMULATION] Sync successful.")
        mock_transaction_id = f"ERP-TRX-{str(uuid.uuid4().hex)[:6].upper()}"
        return True, f"Sync Successful. Transaction ID: {mock_transaction_id}"
    else:
        print("[ERP SIMULATION] Sync failed. ERP system rejected the request.")
        return False, "ERP system returned an error."

def create_purchase_order(order_items):
    """
    Generates a purchase order, groups items by supplier, and syncs with ERP.
    :param order_items: A dictionary of {'SKU': quantity_to_order}
    """
    print("--- Starting Purchase Order Creation ---")
    if not order_items:
        print("Error: No items provided for the purchase order.")
        return

    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'user': os.getenv('DB_USER', 'perishables_management'),
        'password': os.getenv('DB_PASSWORD', 'SoftwareEngineering'),
        'database': os.getenv('DB_NAME', 'SE_DB')
    }
    
    connection = None
    try:
        connection = mysql.connector.connect(**db_config)
        cursor = connection.cursor(dictionary=True)

        # Prepare a query to get details for all required SKUs at once
        skus_to_query = list(order_items.keys())
        format_strings = ','.join(['%s'] * len(skus_to_query))
        query = f"SELECT `Prod ID`, `Prod Name`, `Manufacturer Name` FROM vw_product_suppliers WHERE `Prod ID` IN ({format_strings})"
        
        cursor.execute(query, tuple(skus_to_query))
        product_details = {p['Prod ID']: p for p in cursor.fetchall()}

        # Group items by supplier (Manufacturer Name)
        supplier_orders = {}
        for sku, quantity in order_items.items():
            if sku not in product_details:
                print(f"Warning: SKU '{sku}' not found in database. Skipping.")
                continue
            
            product = product_details[sku]
            supplier = product['Manufacturer Name']
            
            if supplier not in supplier_orders:
                supplier_orders[supplier] = []
            
            supplier_orders[supplier].append({
                "sku": sku,
                "product_name": product['Prod Name'],
                "quantity": quantity
            })
        
        # Generate a unique PO number
        po_number = f"PO-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4().hex)[:6].upper()}"
        
        # Assemble the final PO data object
        po_data = {
            "po_number": po_number,
            "creation_date": datetime.now().isoformat(),
            "orders_by_supplier": supplier_orders
        }

        # --- Display the generated PO (Acceptance Criterion 1) ---
        print(f"Generated Purchase Order: {po_number}")
        print("--------------------------------------------------")
        for supplier, items in supplier_orders.items():
            print(f"Supplier: {supplier}")
            print("Items to Order:")
            for item in items:
                print(f"  - SKU: {item['sku']} ({item['product_name']}), Quantity: {item['quantity']}")
            print("") # Newline for readability
        print("--------------------------------------------------")
        
        # --- Sync with ERP (Acceptance Criterion 2) ---
        if ERP_INTEGRATION_ENABLED:
            success, message = sync_with_erp_api(po_data)
            # --- Display Confirmation (Acceptance Criterion 3) ---
            if success:
                print(f"✔ SUCCESS: Purchase Order {po_number} created and synced with ERP. Details: {message}")
            else:
                print(f"❌ FAILURE: Purchase Order {po_number} was created but FAILED to sync with ERP. Reason: {message}")
        else:
            print(f"✔ SUCCESS: Purchase Order {po_number} created. ERP synchronization is disabled.")

    except mysql.connector.Error as e:
        print(f"\n!!! DATABASE ERROR: {e}")
    except Exception as e:
        print(f"\n!!! AN UNEXPECTED ERROR OCCURRED: {e}")
    finally:
        if connection and connection.is_connected():
            connection.close()
        print("--- Process Finished ---")

if __name__ == "__main__":
    # Define the items and quantities to order.
    # This would typically come from a low-stock report or manual user input.
    order_to_place = {
        'OGT-001': 50,  # Organic Green Tea
        'PCB-004': 30,  # Premium Coffee Beans
        'NON-EXISTENT-SKU': 10, # To test error handling
        'PAS-009': 75, # Pasta Penne
    }
    create_purchase_order(order_to_place)