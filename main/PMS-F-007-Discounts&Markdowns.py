import mysql.connector
from datetime import date, timedelta
import os
from decimal import Decimal # <--- CHANGE 1: Import the Decimal class

# --- Configuration ---
# How many days before expiry should the discount apply?
EXPIRY_THRESHOLD_DAYS = 15

# What discount percentage should be applied?
DISCOUNT_PERCENTAGE = 25

def generate_markdown_report():
    """
    Connects to the database and generates a report of products
    that are near expiry and should be marked down.
    """
    print("--- Starting markdown report generation ---")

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

        today = date.today()
        threshold_date = today + timedelta(days=EXPIRY_THRESHOLD_DAYS)

        query = """
            SELECT SKU, ProductName, Price, ExpiryDate
            FROM vw_product_shelf_life_with_price
            WHERE ExpiryDate >= %s AND ExpiryDate <= %s
            ORDER BY ExpiryDate ASC
        """
        cursor.execute(query, (today, threshold_date))
        products_to_discount = cursor.fetchall()

        if not products_to_discount:
            print(f"No products found expiring in the next {EXPIRY_THRESHOLD_DAYS} days.")
            return

        print(f"\n--- Markdown Suggestion Report (for products expiring by {threshold_date}) ---")
        
        # --- CHANGE 2: Perform the entire calculation using Decimal objects ---
        discount_factor = Decimal(DISCOUNT_PERCENTAGE) / Decimal(100)

        for product in products_to_discount:
            original_price = product['Price'] # This is already a Decimal
            
            # Now we are multiplying a Decimal by a Decimal, which is valid
            discount_amount = original_price * discount_factor
            new_price = original_price - discount_amount

            print(f"MARKDOWN SUGGESTION: Product '{product['ProductName']}' (SKU: {product['SKU']}) is expiring on {product['ExpiryDate']}.")
            print(f"  -> Original Price: ${original_price:.2f}, Apply {DISCOUNT_PERCENTAGE}% Discount -> New Price: ${new_price:.2f}\n")

    except mysql.connector.Error as e:
        print(f"\n!!! DATABASE ERROR: {e}")
    except Exception as e:
        print(f"\n!!! AN UNEXPECTED ERROR OCCURRED: {e}")
    finally:
        if connection and connection.is_connected():
            connection.close()
        print("--- Report finished ---")

if __name__ == "__main__":
    generate_markdown_report()