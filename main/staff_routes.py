"""
Staff API Routes for POS System
File: staff_routes.py
Place this file in the same directory as app.py
"""

from flask import Blueprint, request, jsonify, session
from datetime import datetime
import mysql.connector
from mysql.connector import Error

# Create blueprint
staff_api = Blueprint('staff_api', __name__, url_prefix='/api/staff')

# Database configuration - UPDATE THESE WITH YOUR CREDENTIALS
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  # Change to your MySQL username
    'password': 'your_password',  # Change to your MySQL password
    'database': 'marketman'
}

def get_db_connection():
    """Create and return database connection"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

@staff_api.route('/inventory', methods=['GET'])
def get_inventory():
    """Get all inventory items for POS system"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Fetch all inventory items
        query = """
            SELECT 
                product_id as id,
                product_name as name,
                category,
                quantity,
                value,
                expiry_date,
                supplier
            FROM inventory
            WHERE quantity > 0
            ORDER BY product_name
        """
        
        cursor.execute(query)
        inventory = cursor.fetchall()
        
        # Convert datetime objects to strings
        for item in inventory:
            if item.get('expiry_date'):
                item['expiry_date'] = item['expiry_date'].isoformat()
        
        return jsonify(inventory), 200
        
    except Error as e:
        print(f"Error fetching inventory: {e}")
        return jsonify({'error': str(e)}), 500
    
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@staff_api.route('/today-stats', methods=['GET'])
def get_today_stats():
    """Get today's sales statistics"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Get today's stats
        query = """
            SELECT 
                COALESCE(SUM(total_value), 0) as total_sales,
                COUNT(DISTINCT sale_id) as transaction_count,
                COALESCE(SUM(quantity_sold), 0) as items_sold
            FROM sales
            WHERE DATE(sale_date) = CURDATE()
        """
        
        cursor.execute(query)
        stats = cursor.fetchone()
        
        return jsonify({
            'total_sales': float(stats['total_sales']),
            'transaction_count': int(stats['transaction_count']),
            'items_sold': int(stats['items_sold'])
        }), 200
        
    except Error as e:
        print(f"Error fetching stats: {e}")
        return jsonify({'error': str(e)}), 500
    
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

@staff_api.route('/process-sale', methods=['POST'])
def process_sale():
    """Process a complete sale transaction"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'success': False, 'error': 'Database connection failed'}), 500
    
    try:
        data = request.get_json()
        
        # Validate request data
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        items = data.get('items', [])
        payment_method = data.get('payment_method', 'cash')
        
        if not items:
            return jsonify({'success': False, 'error': 'No items in sale'}), 400
        
        cursor = connection.cursor(dictionary=True)
        
        # Get current user from session (default to 'Staff' if not set)
        sold_by = session.get('username', 'Staff')
        
        # Start transaction
        connection.start_transaction()
        
        sale_records = []
        inventory_updates = []
        
        # Process each item
        for item in items:
            product_id = item.get('id')
            quantity = item.get('quantity', 1)
            price = item.get('price')
            
            if not product_id or not price or quantity <= 0:
                connection.rollback()
                return jsonify({'success': False, 'error': f'Invalid item data: {item}'}), 400
            
            # Check inventory availability
            cursor.execute(
                "SELECT quantity FROM inventory WHERE product_id = %s",
                (product_id,)
            )
            inventory_item = cursor.fetchone()
            
            if not inventory_item:
                connection.rollback()
                return jsonify({'success': False, 'error': f'Product {product_id} not found'}), 404
            
            if inventory_item['quantity'] < quantity:
                connection.rollback()
                return jsonify({
                    'success': False, 
                    'error': f'Insufficient stock for {product_id}. Available: {inventory_item["quantity"]}'
                }), 400
            
            # Prepare sale record
            total_value = round(price * quantity, 2)
            sale_records.append({
                'product_id': product_id,
                'quantity_sold': quantity,
                'unit_price': price,
                'total_value': total_value,
                'payment_method': payment_method,
                'sold_by': sold_by
            })
            
            # Prepare inventory update
            inventory_updates.append({
                'product_id': product_id,
                'quantity_to_deduct': quantity
            })
        
        # Insert all sale records
        insert_sale_query = """
            INSERT INTO sales 
            (product_id, quantity_sold, unit_price, total_value, sale_date, customer_type, payment_method, sold_by)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        current_time = datetime.now()
        customer_type = 'Walk-in'  # Default customer type
        sale_id = None
        
        for record in sale_records:
            cursor.execute(insert_sale_query, (
                record['product_id'],
                record['quantity_sold'],
                record['unit_price'],
                record['total_value'],
                current_time,
                customer_type,
                record['payment_method'],
                record['sold_by']
            ))
            
            # Get the first sale_id
            if sale_id is None:
                sale_id = cursor.lastrowid
        
        # Update inventory quantities
        update_inventory_query = """
            UPDATE inventory 
            SET quantity = quantity - %s 
            WHERE product_id = %s
        """
        
        for update in inventory_updates:
            cursor.execute(update_inventory_query, (
                update['quantity_to_deduct'],
                update['product_id']
            ))
        
        # Commit transaction
        connection.commit()
        
        print(f"✅ Sale {sale_id} processed successfully!")
        
        return jsonify({
            'success': True,
            'sale_id': sale_id,
            'message': 'Sale processed successfully',
            'items': items,
            'payment_method': payment_method,
            'subtotal': data.get('subtotal', 0),
            'discount': data.get('discount', 0),
            'tax': data.get('tax', 0),
            'total': data.get('total', 0),
            'discount_percent': data.get('discount_percent', 0)
        }), 200
        
    except Error as e:
        if connection:
            connection.rollback()
        print(f"❌ Database Error processing sale: {e}")
        return jsonify({'success': False, 'error': f'Database error: {str(e)}'}), 500
    
    except Exception as e:
        if connection:
            connection.rollback()
        print(f"❌ Unexpected error: {e}")
        return jsonify({'success': False, 'error': 'An unexpected error occurred'}), 500
    
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

@staff_api.route('/receipt/<int:sale_id>', methods=['GET'])
def get_receipt(sale_id):
    """Get receipt data for a specific sale"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Get sale details
        query = """
            SELECT 
                s.sale_id,
                s.product_id as id,
                i.product_name as name,
                s.quantity_sold as quantity,
                s.unit_price as price,
                s.total_value,
                s.payment_method,
                s.sale_date as timestamp
            FROM sales s
            JOIN inventory i ON s.product_id = i.product_id
            WHERE s.sale_id = %s
        """
        
        cursor.execute(query, (sale_id,))
        items = cursor.fetchall()
        
        if not items:
            return jsonify({'error': 'Receipt not found'}), 404
        
        # Convert datetime to string
        for item in items:
            if item.get('timestamp'):
                item['timestamp'] = item['timestamp'].isoformat()
        
        # Calculate totals
        subtotal = sum(item['total_value'] for item in items)
        # Assuming 5% tax and no discount for historical receipts
        tax = subtotal * 0.05
        discount = 0
        discount_percent = 0
        total = subtotal + tax
        
        return jsonify({
            'sale_id': sale_id,
            'items': items,
            'payment_method': items[0]['payment_method'],
            'subtotal': float(subtotal),
            'discount': discount,
            'tax': float(tax),
            'total': float(total),
            'discount_percent': discount_percent,
            'timestamp': items[0]['timestamp']
        }), 200
        
    except Error as e:
        print(f"Error fetching receipt: {e}")
        return jsonify({'error': str(e)}), 500
    
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()