import mysql.connector
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from decimal import Decimal
import json
import sys

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Legendary101#",
    "database": "SE_DB",
    "autocommit": False
}

class WasteReportDB:
    def __init__(self, cfg=DB_CONFIG):
        self.cfg = cfg
        self.conn = None

    def connect(self):
        """Connect or reuse an existing MySQL connection."""
        if self.conn is None or not self.conn.is_connected():
            self.conn = mysql.connector.connect(
                host=self.cfg['host'],
                user=self.cfg['user'],
                password=self.cfg['password'],
                database=self.cfg['database'],
                autocommit=self.cfg.get('autocommit', False),
                allow_local_infile=True
            )
        return self.conn

    def close(self):
        """Safely close the connection."""
        if self.conn and self.conn.is_connected():
            self.conn.close()
            self.conn = None

    # -------------------- INPUT VALIDATION --------------------
    def get_valid_integer(self, prompt: str, min_val: int = None, max_val: int = None) -> int:
        """Get validated integer input from user."""
        while True:
            try:
                value = input(prompt).strip()
                
                # Check if input is empty or contains non-numeric characters
                if not value:
                    print("❌ Input cannot be empty. Please try again.")
                    continue
                
                int_value = int(value)
                
                if min_val is not None and int_value < min_val:
                    print(f"❌ Value must be at least {min_val}. Please try again.")
                    continue
                
                if max_val is not None and int_value > max_val:
                    print(f"❌ Value must be at most {max_val}. Please try again.")
                    continue
                
                return int_value
            
            except ValueError as e:
                print(f"❌ Invalid input: '{value}' is not a valid number. Please enter a numeric value.")
                continue
            except EOFError:
                print("\n❌ Input stream closed unexpectedly.")
                sys.exit(1)
            except KeyboardInterrupt:
                print("\n\n⚠️ Operation cancelled by user.")
                sys.exit(0)

    def get_valid_string(self, prompt: str, allow_empty: bool = False) -> Optional[str]:
        """Get validated string input from user."""
        while True:
            try:
                value = input(prompt).strip()
                
                if not value and not allow_empty:
                    print("❌ Input cannot be empty. Please try again.")
                    continue
                
                return value if value else None
            
            except EOFError:
                print("\n❌ Input stream closed unexpectedly.")
                sys.exit(1)
            except KeyboardInterrupt:
                print("\n\n⚠️ Operation cancelled by user.")
                sys.exit(0)

    def get_valid_date(self, prompt: str) -> datetime:
        """Get validated date input from user."""
        while True:
            try:
                date_str = input(prompt).strip()
                
                if not date_str:
                    print("❌ Date cannot be empty. Please try again.")
                    continue
                
                return datetime.strptime(date_str, "%Y-%m-%d")
            
            except ValueError:
                print("❌ Invalid date format. Please use YYYY-MM-DD format (e.g., 2024-11-04).")
                continue
            except EOFError:
                print("\n❌ Input stream closed unexpectedly.")
                sys.exit(1)
            except KeyboardInterrupt:
                print("\n\n⚠️ Operation cancelled by user.")
                sys.exit(0)

    # -------------------- WASTE LOGGING --------------------
    def log_waste(self, prod_id: str, quantity: int, cause_id: int, 
                  notes: str = None, logged_by: str = "admin") -> int:
        """
        Log a waste entry for a product.
        
        Args:
            prod_id: Product ID from products table
            quantity: Quantity being wasted
            cause_id: Waste cause ID (1=Expired, 2=Damaged, 3=Improper Storage, etc.)
            notes: Additional notes
            logged_by: User who logged the waste
            
        Returns:
            waste_id of the created entry
        """
        conn = self.connect()
        cur = conn.cursor(dictionary=True)
        
        try:
            # Ensure any previous transaction is closed
            if conn.in_transaction:
                conn.commit()
            
            conn.start_transaction()
            
            # Validate waste cause ID
            cur.execute("""
                SELECT cause_id, cause_name 
                FROM waste_causes 
                WHERE cause_id = %s AND is_active = 1
            """, (cause_id,))
            
            cause = cur.fetchone()
            if not cause:
                raise ValueError(f"❌ Invalid waste cause ID: {cause_id}. Please select a valid cause from the list.")  # nosec B608
            
            # Get product details including cost and current quantity
            cur.execute("""
                SELECT `Prod Name`, Price, `Expiry Date`, Quantity
                FROM products
                WHERE `Prod ID` = %s
                LIMIT 1
            """, (prod_id,))
            
            product = cur.fetchone()
            if not product:
                raise ValueError(f"❌ Product ID '{prod_id}' not found in inventory. Please check the Product ID and try again.")
            
            # Check if sufficient quantity is available
            current_quantity = product['Quantity']
            if current_quantity < quantity:
                raise ValueError(
                    f"❌ Insufficient quantity for product '{product['Prod Name']}' (ID: {prod_id}).\n"
                    f"   Requested: {quantity} units\n"
                    f"   Available: {current_quantity} units\n"
                    f"   Please enter a quantity less than or equal to {current_quantity}."
                )
            
            unit_cost = float(product['Price'])
            total_value = unit_cost * quantity
            expiry_date = product['Expiry Date']
            
            # Insert waste log entry
            cur.execute("""
                INSERT INTO waste_log 
                (`Prod ID`, quantity_wasted, unit_cost, total_value, 
                 waste_cause_id, waste_date, expiry_date, logged_by, logged_at, notes)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (prod_id, quantity, unit_cost, total_value, 
                  cause_id, datetime.now().date(), expiry_date, logged_by, 
                  datetime.now(), notes))
            
            waste_id = cur.lastrowid
            
            # Update product quantity in products table
            cur.execute("""
                UPDATE products
                SET Quantity = Quantity - %s
                WHERE `Prod ID` = %s
            """, (quantity, prod_id))
            
            conn.commit()
            print(f"\n✅ Waste logged successfully!")
            print(f"   Product: {product['Prod Name']} (ID: {prod_id})")
            print(f"   Quantity wasted: {quantity} units")
            print(f"   Remaining quantity: {current_quantity - quantity} units")
            print(f"   Cause: {cause['cause_name']}")
            print(f"   Waste ID: {waste_id}")
            return waste_id
            
        except ValueError as ve:
            if conn.in_transaction:
                conn.rollback()
            raise ve
        except Exception as e:
            if conn.in_transaction:
                conn.rollback()
            raise e
        finally:
            cur.close()

    # -------------------- REPORT GENERATION --------------------
    def generate_waste_report(self, report_type: str = "monthly", 
                            start_date: datetime = None, 
                            end_date: datetime = None,
                            cause_filter: int = None) -> Dict:
        """
        Generate comprehensive waste report.
        
        Args:
            report_type: 'daily', 'weekly', 'monthly', 'custom'
            start_date: Start date for custom range
            end_date: End date for custom range
            cause_filter: Optional waste cause ID filter
            
        Returns:
            Dictionary containing report data
        """
        conn = self.connect()
        cur = conn.cursor(dictionary=True)
        
        # Determine date range
        if report_type == "daily":
            start_date = datetime.now().date()
            end_date = datetime.now().date()
        elif report_type == "weekly":
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=7)
        elif report_type == "monthly":
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=30)
        elif report_type == "custom":
            if not start_date or not end_date:
                raise ValueError("Custom report requires start_date and end_date")
        else:
            raise ValueError("Invalid report_type")
        
        try:
            # Build parameters list
            params = [start_date, end_date]
            
            # Get total waste summary
            if cause_filter:
                summary_query = """
                    SELECT 
                        COUNT(*) as total_entries,
                        SUM(wl.quantity_wasted) as total_quantity,
                        SUM(wl.total_value) as total_value,
                        AVG(wl.total_value) as avg_value_per_entry
                    FROM waste_log wl
                    WHERE wl.waste_date BETWEEN %s AND %s AND wl.waste_cause_id = %s
                """
                cur.execute(summary_query, tuple(params + [cause_filter]))
            else:
                summary_query = """
                    SELECT 
                        COUNT(*) as total_entries,
                        SUM(wl.quantity_wasted) as total_quantity,
                        SUM(wl.total_value) as total_value,
                        AVG(wl.total_value) as avg_value_per_entry
                    FROM waste_log wl
                    WHERE wl.waste_date BETWEEN %s AND %s
                """
                cur.execute(summary_query, tuple(params))
            
            summary = cur.fetchone()
            
            # Get waste by cause breakdown
            if cause_filter:
                # When filtering, percentage should be 100% since we're only looking at one cause
                cause_query = """
                    SELECT 
                        wc.cause_name,
                        wc.cause_id,
                        COUNT(*) as entry_count,
                        SUM(wl.quantity_wasted) as total_quantity,
                        SUM(wl.total_value) as total_value,
                        100.00 as percentage
                    FROM waste_log wl
                    JOIN waste_causes wc ON wl.waste_cause_id = wc.cause_id
                    WHERE wl.waste_date BETWEEN %s AND %s AND wl.waste_cause_id = %s
                    GROUP BY wc.cause_id, wc.cause_name
                    ORDER BY total_value DESC
                """
                cur.execute(cause_query, tuple(params + [cause_filter]))
            else:
                # When not filtering, calculate actual percentages
                cause_query = """
                    SELECT 
                        wc.cause_name,
                        wc.cause_id,
                        COUNT(*) as entry_count,
                        SUM(wl.quantity_wasted) as total_quantity,
                        SUM(wl.total_value) as total_value,
                        ROUND((SUM(wl.total_value) / 
                            (SELECT SUM(total_value) FROM waste_log 
                             WHERE waste_date BETWEEN %s AND %s)) * 100, 2) as percentage
                    FROM waste_log wl
                    JOIN waste_causes wc ON wl.waste_cause_id = wc.cause_id
                    WHERE wl.waste_date BETWEEN %s AND %s
                    GROUP BY wc.cause_id, wc.cause_name
                    ORDER BY total_value DESC
                """
                cur.execute(cause_query, tuple([start_date, end_date, start_date, end_date]))
            
            cause_breakdown = cur.fetchall()
            
            # Get detailed waste entries
            if cause_filter:
                detail_query = """
                    SELECT 
                        wl.waste_id,
                        wl.`Prod ID`,
                        p.`Prod Name`,
                        wl.quantity_wasted,
                        wl.unit_cost,
                        wl.total_value,
                        wc.cause_name,
                        wl.waste_date,
                        wl.expiry_date,
                        wl.logged_by,
                        wl.notes
                    FROM waste_log wl
                    JOIN products p ON wl.`Prod ID` = p.`Prod ID`
                    JOIN waste_causes wc ON wl.waste_cause_id = wc.cause_id
                    WHERE wl.waste_date BETWEEN %s AND %s AND wl.waste_cause_id = %s
                    ORDER BY wl.waste_date DESC, wl.total_value DESC
                """
                cur.execute(detail_query, tuple(params + [cause_filter]))
            else:
                detail_query = """
                    SELECT 
                        wl.waste_id,
                        wl.`Prod ID`,
                        p.`Prod Name`,
                        wl.quantity_wasted,
                        wl.unit_cost,
                        wl.total_value,
                        wc.cause_name,
                        wl.waste_date,
                        wl.expiry_date,
                        wl.logged_by,
                        wl.notes
                    FROM waste_log wl
                    JOIN products p ON wl.`Prod ID` = p.`Prod ID`
                    JOIN waste_causes wc ON wl.waste_cause_id = wc.cause_id
                    WHERE wl.waste_date BETWEEN %s AND %s
                    ORDER BY wl.waste_date DESC, wl.total_value DESC
                """
                cur.execute(detail_query, tuple(params))
            
            detailed_entries = cur.fetchall()
            
            # Calculate spoilage rate (waste value vs average inventory value)
            cur.execute("""
                SELECT AVG(Quantity * Price) as avg_inventory_value
                FROM products
                WHERE Quantity > 0
            """)
            
            avg_inventory = cur.fetchone()
            avg_inventory_value = float(avg_inventory['avg_inventory_value'] or 0)
            
            total_waste_value = float(summary['total_value'] or 0)
            spoilage_rate = (total_waste_value / avg_inventory_value * 100) if avg_inventory_value > 0 else 0
            
            # Get high-risk products (most frequently wasted)
            if cause_filter:
                risk_query = """
                    SELECT 
                        wl.`Prod ID`,
                        p.`Prod Name`,
                        COUNT(*) as waste_frequency,
                        SUM(wl.quantity_wasted) as total_wasted,
                        SUM(wl.total_value) as total_waste_value
                    FROM waste_log wl
                    JOIN products p ON wl.`Prod ID` = p.`Prod ID`
                    WHERE wl.waste_date BETWEEN %s AND %s AND wl.waste_cause_id = %s
                    GROUP BY wl.`Prod ID`, p.`Prod Name`
                    ORDER BY waste_frequency DESC, total_waste_value DESC
                    LIMIT 10
                """
                cur.execute(risk_query, tuple(params + [cause_filter]))
            else:
                risk_query = """
                    SELECT 
                        wl.`Prod ID`,
                        p.`Prod Name`,
                        COUNT(*) as waste_frequency,
                        SUM(wl.quantity_wasted) as total_wasted,
                        SUM(wl.total_value) as total_waste_value
                    FROM waste_log wl
                    JOIN products p ON wl.`Prod ID` = p.`Prod ID`
                    WHERE wl.waste_date BETWEEN %s AND %s
                    GROUP BY wl.`Prod ID`, p.`Prod Name`
                    ORDER BY waste_frequency DESC, total_waste_value DESC
                    LIMIT 10
                """
                cur.execute(risk_query, tuple(params))
            
            high_risk_products = cur.fetchall()
            
            # Compile report
            report = {
                "report_metadata": {
                    "report_type": report_type,
                    "start_date": start_date.strftime("%Y-%m-%d"),
                    "end_date": end_date.strftime("%Y-%m-%d"),
                    "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "cause_filter": cause_filter
                },
                "summary": {
                    "total_entries": summary['total_entries'] or 0,
                    "total_quantity_wasted": summary['total_quantity'] or 0,
                    "total_value_wasted": round(total_waste_value, 2),
                    "avg_value_per_entry": round(float(summary['avg_value_per_entry'] or 0), 2),
                    "spoilage_rate_percentage": round(spoilage_rate, 2),
                    "avg_inventory_value": round(avg_inventory_value, 2)
                },
                "cause_breakdown": cause_breakdown,
                "high_risk_products": high_risk_products,
                "detailed_entries": detailed_entries
            }
            
            return report
            
        finally:
            cur.close()

    # -------------------- DISPLAY FUNCTIONS --------------------
    def display_report(self, report: Dict):
        """Display waste report in formatted console output."""
        print("\n" + "="*80)
        
        # Show filter info if applicable
        filter_text = ""
        if report['report_metadata']['cause_filter']:
            filter_text = f" (Filtered by Cause ID: {report['report_metadata']['cause_filter']})"
        
        print(f"📊 WASTE REPORT - {report['report_metadata']['report_type'].upper()}{filter_text}")
        print("="*80)
        print(f"Period: {report['report_metadata']['start_date']} to {report['report_metadata']['end_date']}")
        print(f"Generated: {report['report_metadata']['generated_at']}")
        print("="*80)
        
        # Summary
        summary = report['summary']
        print("\n📈 SUMMARY:")
        print(f"  • Total Waste Entries: {summary['total_entries']}")
        print(f"  • Total Quantity Wasted: {summary['total_quantity_wasted']} units")
        print(f"  • Total Value Wasted: ₹{summary['total_value_wasted']:,.2f}")
        print(f"  • Average Value per Entry: ₹{summary['avg_value_per_entry']:,.2f}")
        print(f"  • Spoilage Rate: {summary['spoilage_rate_percentage']:.2f}%")
        
        # Alert based on spoilage rate
        if summary['spoilage_rate_percentage'] > 5:
            print("  ⚠️  CRITICAL: Spoilage rate exceeds 5%!")
        elif summary['spoilage_rate_percentage'] > 2:
            print("  ⚠️  WARNING: Spoilage rate exceeds 2%")
        
        # Cause Breakdown
        if report['report_metadata']['cause_filter']:
            print("\n📋 WASTE BREAKDOWN (Filtered):")
        else:
            print("\n📋 WASTE BY CAUSE:")
            
        if report['cause_breakdown']:
            for cause in report['cause_breakdown']:
                print(f"  • {cause['cause_name']}:")
                print(f"    - Entries: {cause['entry_count']}")
                print(f"    - Quantity: {cause['total_quantity']} units")
                
                # Only show percentage if not filtering
                if report['report_metadata']['cause_filter']:
                    print(f"    - Value: ₹{float(cause['total_value']):,.2f}")
                else:
                    print(f"    - Value: ₹{float(cause['total_value']):,.2f} ({cause['percentage']}%)")
        else:
            print("  No waste recorded in this period.")
        
        # High Risk Products
        print("\n⚠️  HIGH RISK PRODUCTS (Most Frequently Wasted):")
        if report['high_risk_products']:
            for i, prod in enumerate(report['high_risk_products'], 1):
                print(f"  {i}. {prod['Prod Name']} ({prod['Prod ID']})")
                print(f"     - Waste Frequency: {prod['waste_frequency']} times")
                print(f"     - Total Wasted: {prod['total_wasted']} units")
                print(f"     - Total Value Lost: ₹{float(prod['total_waste_value']):,.2f}")
        else:
            print("  No high-risk products identified.")
        
        # Detailed Entries (show first 10)
        print("\n📝 DETAILED ENTRIES (Recent):")
        entries = report['detailed_entries'][:10]
        if entries:
            for entry in entries:
                print(f"\n  ID: {entry['waste_id']} | {entry['Prod Name']} ({entry['Prod ID']})")
                print(f"  Quantity: {entry['quantity_wasted']} | Value: ₹{float(entry['total_value']):,.2f}")
                print(f"  Cause: {entry['cause_name']} | Date: {entry['waste_date']}")
                print(f"  Logged by: {entry['logged_by']}")
                if entry['notes']:
                    print(f"  Notes: {entry['notes']}")
        else:
            print("  No entries to display.")
        
        print("\n" + "="*80)

    def export_report_json(self, report: Dict, filename: str = None):
        """Export report to JSON file."""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"waste_report_{timestamp}.json"
        
        # Convert Decimal to float for JSON serialization
        def convert_decimal(obj):
            if isinstance(obj, Decimal):
                return float(obj)
            raise TypeError
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2, default=convert_decimal)
        
        print(f"\n✅ Report exported to {filename}")

    # -------------------- UTILITY FUNCTIONS --------------------
    def get_waste_causes(self) -> List[Dict]:
        """Get list of all waste causes."""
        conn = self.connect()
        cur = conn.cursor(dictionary=True)
        
        cur.execute("SELECT * FROM waste_causes WHERE is_active = 1 ORDER BY cause_id")
        causes = cur.fetchall()
        cur.close()
        
        return causes

    def initialize_waste_tables(self):
        """Create waste_log and waste_causes tables if they don't exist."""
        conn = self.connect()
        cur = conn.cursor()
        
        try:
            # Ensure we're not in a transaction
            if conn.in_transaction:
                conn.commit()
            
            print("  → Checking waste_causes table...")
            # Create waste_causes table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS waste_causes (
                    cause_id INT PRIMARY KEY AUTO_INCREMENT,
                    cause_name VARCHAR(100) NOT NULL,
                    cause_description TEXT,
                    is_active BOOLEAN DEFAULT 1
                )
            """)
            
            print("  → Checking waste_log table...")
            
            # Check if waste_log table exists and has batch_number column
            cur.execute("""
                SELECT COUNT(*) 
                FROM information_schema.COLUMNS 
                WHERE TABLE_SCHEMA = %s 
                AND TABLE_NAME = 'waste_log' 
                AND COLUMN_NAME = 'batch_number'
            """, (self.cfg['database'],))
            
            has_batch_column = cur.fetchone()[0] > 0
            
            if has_batch_column:
                print("  → Removing batch_number column from existing waste_log table...")
                cur.execute("""
                    ALTER TABLE waste_log 
                    DROP COLUMN batch_number
                """)
                print("  → batch_number column removed successfully")
            
            # Create waste_log table (if doesn't exist)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS waste_log (
                    waste_id INT PRIMARY KEY AUTO_INCREMENT,
                    `Prod ID` VARCHAR(50) NOT NULL,
                    quantity_wasted INT NOT NULL,
                    unit_cost DECIMAL(10, 2) NOT NULL,
                    total_value DECIMAL(10, 2) NOT NULL,
                    waste_cause_id INT NOT NULL,
                    waste_date DATE NOT NULL,
                    expiry_date DATE,
                    logged_by VARCHAR(100) NOT NULL,
                    logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    notes TEXT,
                    FOREIGN KEY (waste_cause_id) REFERENCES waste_causes(cause_id),
                    FOREIGN KEY (`Prod ID`) REFERENCES products(`Prod ID`)
                )
            """)
            
            print("  → Checking default waste causes...")
            # Insert default waste causes
            cur.execute("SELECT COUNT(*) as cnt FROM waste_causes")
            count = cur.fetchone()[0]
            
            if count == 0:
                print("  → Populating default waste causes...")
                default_causes = [
                    ("Expired", "Product reached expiration date"),
                    ("Damaged", "Physical damage to product"),
                    ("Improper Storage", "Spoiled due to storage condition issues"),
                    ("Recalled", "Manufacturer recall"),
                    ("Contaminated", "Product contamination"),
                    ("Other", "Other reason")
                ]
                cur.executemany(
                    "INSERT INTO waste_causes (cause_name, cause_description) VALUES (%s, %s)",
                    default_causes
                )
                print(f"  → Added {len(default_causes)} default waste causes")
            else:
                print(f"  → Found {count} existing waste causes")
            
            conn.commit()
            
        except mysql.connector.Error as e:
            if conn.in_transaction:
                conn.rollback()
            print(f"  ⚠️ Database error: {e}")
            raise e
        finally:
            cur.close()


# -------------------- MAIN PROGRAM --------------------
def main():
    db = WasteReportDB()
    
    try:
        print("\n=== 🗑️ WASTE MANAGEMENT & REPORTING SYSTEM ===")
        print("=" * 50)
        
        # Check if stdin is available
        if not sys.stdin.isatty():
            print("⚠️ Warning: Running in non-interactive mode.")
            print("This program requires interactive input.")
            return
        
        # Initialize tables automatically if they don't exist
        print("\n🔧 Checking database tables...")
        db.initialize_waste_tables()
        print("✅ Database ready")
        
        # Main loop - keep running until user chooses to exit
        while True:
            print("\n" + "=" * 50)
            print("Select an option:")
            print("1. Log waste entry")
            print("2. Generate waste report")
            print("3. View waste causes")
            print("4. Exit")
            
            choice = db.get_valid_integer("\nEnter choice (1-4): ", 1, 4)
            
            if choice == 1:
                # Log waste
                print("\n--- Log Waste Entry ---")
                
                try:
                    # Show available causes
                    causes = db.get_waste_causes()
                    print("\nAvailable Waste Causes:")
                    for cause in causes:
                        print(f"  {cause['cause_id']}. {cause['cause_name']} - {cause['cause_description']}")
                    
                    prod_id = db.get_valid_string("\nEnter Product ID: ", allow_empty=False)
                    quantity = db.get_valid_integer("Enter quantity wasted: ", min_val=1)
                    cause_id = db.get_valid_integer("Enter waste cause ID: ", min_val=1)
                    notes = db.get_valid_string("Enter notes (optional, press Enter to skip): ", allow_empty=True)
                    
                    waste_id = db.log_waste(prod_id, quantity, cause_id, notes)
                
                except ValueError as ve:
                    print(f"\n{'='*60}")
                    print(f"{ve}")
                    print(f"{'='*60}")
                    print("❌ Waste entry failed. Please try again with correct information.")
                except Exception as e:
                    print(f"\n⚠️ Unexpected error: {e}")
                    print("❌ Waste entry failed.")
            
            elif choice == 2:
                # Generate report
                print("\n--- Generate Waste Report ---")
                print("Report Types:")
                print("1. Daily")
                print("2. Weekly")
                print("3. Monthly")
                print("4. Custom range")
                
                report_choice = db.get_valid_integer("\nSelect report type (1-4): ", 1, 4)
                
                report_types = {1: "daily", 2: "weekly", 3: "monthly", 4: "custom"}
                report_type = report_types[report_choice]
                
                start_date = None
                end_date = None
                
                if report_type == "custom":
                    start_date = db.get_valid_date("Enter start date (YYYY-MM-DD): ")
                    end_date = db.get_valid_date("Enter end date (YYYY-MM-DD): ")
                
                # Optional cause filter
                filter_choice = db.get_valid_string("\nFilter by specific waste cause? (y/n): ", allow_empty=False)
                cause_filter = None
                if filter_choice.lower() == 'y':
                    causes = db.get_waste_causes()
                    print("\nAvailable Waste Causes:")
                    for cause in causes:
                        print(f"  {cause['cause_id']}. {cause['cause_name']}")
                    cause_filter = db.get_valid_integer("Enter cause ID: ", min_val=1)
                
                print("\n🔄 Generating report...")
                report = db.generate_waste_report(report_type, start_date, end_date, cause_filter)
                db.display_report(report)
            
            elif choice == 3:
                # View causes
                causes = db.get_waste_causes()
                print("\n📋 Available Waste Causes:")
                for cause in causes:
                    status = "✅" if cause['is_active'] else "❌"
                    print(f"  {status} {cause['cause_id']}. {cause['cause_name']}")
                    print(f"     {cause['cause_description']}")
            
            elif choice == 4:
                print("\n👋 Exiting system...")
                break
    
    except KeyboardInterrupt:
        print("\n\n⚠️ Program interrupted by user.")
        db.close()
        print("🔒 Connection closed.")
    except Exception as e:
        print(f"\n⚠️ Unexpected system error: {e}")
        import traceback
        traceback.print_exc()
        db.close()
        print("🔒 Connection closed.")
    else:
        # Normal exit - close connection
        db.close()
        print("🔒 Connection closed.")


if __name__ == "__main__":
    main()