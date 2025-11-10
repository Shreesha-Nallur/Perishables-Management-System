import mysql.connector
import logging
from datetime import datetime

# 🧾 Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s]: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

# ⚙️ Database connection
def get_db_connection():
    """Connect to SE_DB database."""
    return mysql.connector.connect(
        host="127.0.0.1",
        user="perishables_management",
        password="SoftwareEngineering",
        database="SE_DB",
        port=3306
    )

# 📦 Fetch product stock
def get_product_stock(product_id):
    """Fetch current stock of product."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT `Stock` FROM products WHERE `Prod ID` = %s", (product_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row[0] if row else None

# 🧾 Record a sale transaction
def record_sale(transaction_id, product_id, quantity, total_price):
    """Record a sale and update stock in real-time."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT `Stock` FROM products WHERE `Prod ID` = %s", (product_id,))
        result = cur.fetchone()

        if not result:
            logger.warning(f"⚠️ Product {product_id} not found.")
            return

        current_stock = result[0]
        if quantity > current_stock:
            logger.warning(
                f"⚠️ Insufficient stock for Product {product_id}: Requested {quantity}, Available {current_stock}. Sale aborted."
            )
            return

        new_stock = current_stock - quantity

        # 💾 Insert sale record (using Sale_Timestamp)
        cur.execute(
            "INSERT INTO sales (Transaction_ID, Product_ID, Quantity, Total_Price, Sale_Timestamp) "
            "VALUES (%s, %s, %s, %s, %s)",
            (transaction_id, product_id, quantity, total_price, datetime.now())
        )

        # 🔄 Update product stock
        cur.execute("UPDATE products SET `Stock` = %s WHERE `Prod ID` = %s", (new_stock, product_id))
        conn.commit()
        logger.info(f"✅ Sale {transaction_id} recorded for Product {product_id} (Qty: {quantity})")

        # 🔔 Low-stock alert
        if new_stock < 10:
            cur.execute(
                "INSERT INTO notifications (Product_ID, Message) VALUES (%s, %s)",
                (product_id, f"⚠️ Stock low for {product_id}: only {new_stock} left.")
            )
            conn.commit()
            logger.info(f"🔔 Low-stock notification triggered for {product_id}.")
    except mysql.connector.Error as e:
        conn.rollback()
        logger.error(f"❌ Error recording sale: {e}")
    finally:
        cur.close()
        conn.close()

# 🧮 View all sales
def view_sales():
    """View all recorded sales."""
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM sales ORDER BY Sale_Timestamp DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    for r in rows:
        logger.info(f"{r['Transaction_ID']} → {r['Product_ID']} | Qty: {r['Quantity']} | ₹{r['Total_Price']}")
    return rows

# 🚀 Demo
if __name__ == "__main__":
    logger.info("🧾 Real-Time Sales Recording Demo\n")
    record_sale("T999", "OGT-001", 2, 500.0)
    view_sales()
