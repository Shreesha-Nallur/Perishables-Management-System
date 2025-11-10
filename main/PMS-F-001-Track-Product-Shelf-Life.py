import mysql.connector
from datetime import date

def check_product_expiry_robust():
    """
    Robust version with a general exception handler to catch any and all errors.
    """
    print("--- Script starting ---")

    db_config = {
        'host': 'localhost',
        'user': 'perishables_management',
        'password': 'SoftwareEngineering',
        'database': 'SE_DB'
    }
    
    connection = None
    try:
        print("Attempting to connect to the database...")
        connection = mysql.connector.connect(**db_config)
        print(">>> SUCCESS: Successfully connected to the database.")

        cursor = connection.cursor(dictionary=True)
        select_query = "SELECT SKU, ProductName, ExpiryDate FROM vw_product_shelf_life"
        cursor.execute(select_query)
        products = cursor.fetchall()
        print(f">>> INFO: Query returned {len(products)} rows.")

        if not products:
            print("No products found in the view.")
            return

        print("\n--- Checking Product Expiry ---")
        today = date.today()
        expired_products_found = False

        for product in products:
            expiry_date = product["ExpiryDate"]
            if expiry_date and expiry_date < today:
                print(f"!!! ALERT: Product '{product['ProductName']}' (SKU: {product['SKU']}) has expired on {expiry_date}.")
                expired_products_found = True

        if not expired_products_found:
            print("--- No expired products were found. ---")

    # --- THIS IS THE KEY CHANGE ---
    # Catching the general 'Exception' class will reveal ANY error,
    # not just database-specific ones.
    except Exception as e:
        print(f"\n!!! AN UNEXPECTED ERROR OCCURRED: {e}")
        print(f"Error Type: {type(e).__name__}")
        print("--- SCRIPT HALTED DUE TO AN ERROR. ---")

    finally:
        if connection and connection.is_connected():
            connection.close()
            print("\n>>> SUCCESS: MySQL connection is closed.")
        print("--- Script finished ---")

if __name__ == "__main__":
    check_product_expiry_robust()