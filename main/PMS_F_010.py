import logging
from contextlib import contextmanager
import mysql.connector

# ============================================================
# LOGGING CONFIGURATION
# ============================================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s]: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

# ============================================================
# DATABASE CONNECTION
# ============================================================
def db_connect():
    """Establish connection with MySQL database."""
    return mysql.connector.connect(
        host="127.0.0.1",
        user="perishables_management",
        password="SoftwareEngineering",
        database="SE_DB",
        port=3306,
        autocommit=False
    )


@contextmanager
def get_cursor(dictionary=False):
    """Context manager for DB cursor handling."""
    conn = db_connect()
    cur = conn.cursor(dictionary=dictionary)
    try:
        yield cur, conn
        conn.commit()
    except mysql.connector.Error as e:
        conn.rollback()
        logger.error("❌ Transaction failed: %s", e)
        raise
    except Exception as e:
        conn.rollback()
        logger.error("❌ Unexpected error: %s", e)
        raise
    finally:
        cur.close()
        conn.close()

# ============================================================
# CRUD OPERATIONS FOR VENDORS
# ============================================================
def add_vendor(vendor_id, vendor_name, contact_number, address, contract_terms):
    """Add a new vendor record."""
    if not vendor_id or not vendor_name:
        logger.warning("⚠️ Vendor ID and Name are required.")
        return

    query = """
        INSERT INTO vendors (Vendor_ID, Vendor_Name, Contact_Number, Address, Contract_Terms)
        VALUES (%s, %s, %s, %s, %s)
    """

    try:
        with get_cursor() as (cur, conn):
            cur.execute(query, (vendor_id, vendor_name, contact_number, address, contract_terms))
            logger.info("✅ Vendor '%s' added successfully.", vendor_name)
    except mysql.connector.Error as err:
        logger.error("❌ Error adding vendor: %s", err)


def edit_vendor(vendor_id, vendor_name=None, contact_number=None, address=None, contract_terms=None):
    """Edit vendor details dynamically."""
    if not vendor_id:
        logger.warning("⚠️ Vendor ID is required to update vendor details.")
        return

    update_fields = []
    values = []

    if vendor_name:
        update_fields.append("Vendor_Name = %s")
        values.append(vendor_name)
    if contact_number:
        update_fields.append("Contact_Number = %s")
        values.append(contact_number)
    if address:
        update_fields.append("Address = %s")
        values.append(address)
    if contract_terms:
        update_fields.append("Contract_Terms = %s")
        values.append(contract_terms)

    if not update_fields:
        logger.warning("⚠️ No updates provided.")
        return

    values.append(vendor_id)
    query = f"UPDATE vendors SET {', '.join(update_fields)} WHERE Vendor_ID = %s"

    try:
        with get_cursor() as (cur, conn):
            cur.execute(query, tuple(values))
            logger.info("✅ Vendor ID %s updated successfully.", vendor_id)
    except mysql.connector.Error as err:
        logger.error("❌ Error updating vendor: %s", err)


def view_vendors():
    """Fetch and display all vendor records."""
    query = "SELECT * FROM vendors"

    try:
        with get_cursor(dictionary=True) as (cur, conn):
            cur.execute(query)
            vendors = cur.fetchall()

            if not vendors:
                logger.info("⚠️ No vendors found in the database.")
                return []

            logger.info("\n📋 Vendor List:")
            for vendor in vendors:
                logger.info(
                    " - %s: %s (%s) [%s]",
                    vendor['Vendor_ID'],
                    vendor['Vendor_Name'],
                    vendor['Contact_Number'],
                    vendor['Address']
                )
            return vendors
    except mysql.connector.Error as err:
        logger.error("❌ Error fetching vendors: %s", err)
        return []


def delete_vendor(vendor_id):
    """Delete a vendor record."""
    if not vendor_id:
        logger.warning("⚠️ Vendor ID is required for deletion.")
        return

    query = "DELETE FROM vendors WHERE Vendor_ID = %s"
    try:
        with get_cursor() as (cur, conn):
            cur.execute(query, (vendor_id,))
            if cur.rowcount:
                logger.info("🗑️ Vendor ID %s deleted successfully.", vendor_id)
            else:
                logger.warning("⚠️ Vendor ID %s not found.", vendor_id)
    except mysql.connector.Error as err:
        logger.error("❌ Error deleting vendor: %s", err)

# ============================================================
# PRODUCT-VENDOR MAPPING FUNCTIONS
# ============================================================
def map_vendor_to_product(vendor_id, product_id):
    """Link a vendor to a specific product."""
    if not vendor_id or not product_id:
        logger.warning("⚠️ Both Vendor ID and Product ID are required for mapping.")
        return

    query = """
        INSERT INTO vendor_product_mapping (Vendor_ID, Product_ID)
        VALUES (%s, %s)
    """

    try:
        with get_cursor() as (cur, conn):
            cur.execute(query, (vendor_id, product_id))
            logger.info("🔗 Linked Vendor %s with Product %s", vendor_id, product_id)
    except mysql.connector.Error as err:
        logger.error("❌ Error mapping vendor to product: %s", err)


def view_vendor_products(vendor_id):
    """View all products supplied by a vendor."""
    query = """
        SELECT v.Vendor_Name, p.`Prod Name`, p.`Prod ID`, p.Price
        FROM vendor_product_mapping m
        JOIN vendors v ON m.Vendor_ID = v.Vendor_ID
        JOIN products p ON m.Product_ID = p.`Prod ID`
        WHERE v.Vendor_ID = %s
    """

    try:
        with get_cursor(dictionary=True) as (cur, conn):
            cur.execute(query, (vendor_id,))
            records = cur.fetchall()

            logger.info("\n🧾 Products Supplied by Vendor ID %s:", vendor_id)
            if records:
                for record in records:
                    logger.info(
                        " - %s (%s) - ₹%s",
                        record['Prod Name'],
                        record['Prod ID'],
                        record['Price']
                    )
            else:
                logger.info("⚠️ No products linked yet.")
            return records
    except mysql.connector.Error as err:
        logger.error("❌ Error fetching vendor products: %s", err)
        return []

# ============================================================
# MAIN DEMO (for local testing)
# ============================================================
if __name__ == "__main__":
    logger.info("🔧 Vendor Management Demo\n")

    demo_vendor_id = "V999"

    delete_vendor(demo_vendor_id)
    add_vendor(
        demo_vendor_id,
        "Harvest Foods Pvt Ltd",
        "9123456789",
        "Koramangala, Bengaluru",
        "Annual contract with delivery assurance"
    )
    edit_vendor(demo_vendor_id, contact_number="9988776655")
    view_vendors()
    map_vendor_to_product(demo_vendor_id, "OGT-001")
    view_vendor_products(demo_vendor_id)
