import mysql.connector
from datetime import datetime
from typing import List, Tuple, Optional

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Legendary101#",
    "database": "SE_DB",
    "autocommit": False
}

class InventoryDB:
    def __init__(self, cfg=DB_CONFIG):
        self.cfg = cfg
        self.conn = None

    def connect(self):
        """Connect or reuse an existing MySQL connection."""
        if self.conn is None or not self.conn.is_connected():
            self.conn = mysql.connector.connect(**self.cfg)
        return self.conn

    def close(self):
        """Safely close the connection."""
        if self.conn and self.conn.is_connected():
            self.conn.close()
            self.conn = None

    # -------------------- EXPIRY HANDLING --------------------
    def remove_expired(self):
        """Removes expired products from products table."""
        conn = self.connect()
        cur = conn.cursor(dictionary=True)

        cur.execute("""
            SELECT `Prod ID`, `Prod Name`, `Expiry Date`
            FROM products
            WHERE `Expiry Date` < CURDATE()
        """)
        expired = cur.fetchall()

        if expired:
            print("\n🗑️ Removing expired products:")
            for p in expired:
                print(f"  ❌ {p['Prod Name']} ({p['Prod ID']}) expired on {p['Expiry Date']}")
            cur.execute("DELETE FROM products WHERE `Expiry Date` < CURDATE()")
            conn.commit()
        else:
            print("\n✅ No expired products to remove.")

        cur.close()

    def upcoming_expiry_alerts(self):
        """Displays products that will expire within 30 days."""
        conn = self.connect()
        cur = conn.cursor(dictionary=True)

        cur.execute("""
            SELECT `Prod Name`, `Prod ID`, DATEDIFF(`Expiry Date`, CURDATE()) AS days_left
            FROM products
            WHERE DATEDIFF(`Expiry Date`, CURDATE()) BETWEEN 1 AND 30
            ORDER BY days_left ASC
        """)
        alerts = cur.fetchall()
        cur.close()

        if alerts:
            print("\n⚠️ Products nearing expiry:")
            for p in alerts:
                print(f"  ⚠️ {p['Prod Name']} ({p['Prod ID']}) will expire in {p['days_left']} days.")
        else:
            print("\n✅ No products nearing expiry.")

    # -------------------- FIFO / FEFO HANDLER --------------------
    def consume_stock(self, prod_id: str, qty: int, policy: str = "FIFO") -> List[Tuple[str, int]]:
        """Consumes stock using FIFO or FEFO policy."""
        if qty <= 0:
            raise ValueError("Quantity must be greater than 0")

        conn = self.connect()
        cur = conn.cursor(dictionary=True)

        try:
            # Ensure no other transaction is pending
            conn.rollback()

            conn.start_transaction()

            # Choose ordering
            if policy.upper() == "FEFO":
                order_by = "`Expiry Date` ASC, `Stocking Date` ASC"
            else:
                order_by = "`Stocking Date` ASC, `Expiry Date` ASC"

            # Fetch valid stock (skip expired)
            cur.execute(f"""
                SELECT `Prod ID`, `Prod Name`, `Quantity`, `Expiry Date`
                FROM products
                WHERE `Prod ID` = %s AND `Quantity` > 0 AND 
                      (`Expiry Date` IS NULL OR `Expiry Date` >= CURDATE())
                ORDER BY {order_by}
                FOR UPDATE
            """, (prod_id,))
            rows = cur.fetchall()

            if not rows:
                raise RuntimeError(f"No valid (non-expired) stock found for product '{prod_id}'")

            to_take = qty
            consumed = []

            for row in rows:
                if to_take <= 0:
                    break

                available = row["Quantity"]
                take = min(available, to_take)

                cur.execute("""
                    UPDATE products
                    SET Quantity = Quantity - %s, `Transaction Date` = %s
                    WHERE `Prod ID` = %s
                """, (take, datetime.now().date(), row["Prod ID"]))

                consumed.append((row["Prod ID"], take))
                to_take -= take

            if to_take > 0:
                conn.rollback()
                raise RuntimeError(f"Insufficient stock: requested {qty}, available {qty - to_take}")

            conn.commit()
            return consumed

        except Exception as e:
            conn.rollback()
            raise e

        finally:
            cur.close()

    # -------------------- STOCK DISPLAY --------------------
    def show_stock(self, prod_id: Optional[str] = None):
        conn = self.connect()
        cur = conn.cursor(dictionary=True)

        sql = "SELECT `Prod ID`, `Prod Name`, Quantity, `Expiry Date`, `Stocking Date` FROM products"
        if prod_id:
            sql += " WHERE `Prod ID` = %s"
            cur.execute(sql, (prod_id,))
        else:
            cur.execute(sql)

        rows = cur.fetchall()
        cur.close()
        return rows


# -------------------- MAIN PROGRAM --------------------
if __name__ == "__main__":
    db = InventoryDB()
    try:
        print("\n=== 🏪 Inventory System (FIFO/FEFO + Expiry Management) ===")

        # 1️⃣ Auto-remove expired
        db.remove_expired()

        # 2️⃣ Show products nearing expiry
        db.upcoming_expiry_alerts()

        # 3️⃣ User input for transaction
        prod_id = input("\nEnter Product ID to sell: ").strip()
        qty = int(input("Enter quantity to consume: ").strip())
        policy = input("Enter policy (FIFO / FEFO): ").strip().upper()

        consumed = db.consume_stock(prod_id, qty, policy)
        print(f"\n✅ {policy} Transaction Successful!")
        for pid, taken in consumed:
            print(f"   - {pid}: {taken} units deducted")

        # 4️⃣ Show remaining stock
        print("\n📦 Remaining Stock:")
        for row in db.show_stock(prod_id):
            print(f"  → {row['Prod ID']} | {row['Prod Name']} | Qty: {row['Quantity']} | Expiry: {row['Expiry Date']} | Stocked: {row['Stocking Date']}")

    except Exception as e:
        print(f"⚠️ Error: {e}")

    finally:
        db.close()
        print("\n🔒 Connection closed.")
