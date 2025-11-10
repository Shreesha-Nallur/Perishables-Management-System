from flask import Flask, render_template, jsonify, session, redirect, url_for, request, Response
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
from functools import wraps
import os
import sys
from config import config 
import base64
import cv2
import numpy as np
import json
import ast
import csv
from io import StringIO

from PMS_F_003 import InventoryDB 
from PMS_F_008 import WasteReportDB  

app = Flask(__name__)

env = os.getenv('FLASK_ENV', 'development')
app.config.from_object(config[env])

db = SQLAlchemy(app)

inventory_db = InventoryDB()
waste_db = WasteReportDB()

def role_required(roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                if request.accept_mimetypes.accept_html:
                    return redirect(url_for('login', next=request.url))
                return jsonify({'error': 'Authentication required'}), 401
                
            if 'user_role' not in session or session['user_role'] not in roles:
                return jsonify({'error': 'Unauthorized access'}), 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Database Models
class Product(db.Model):
    __tablename__ = 'products'
    product_id = db.Column('Prod ID', db.String(20), primary_key=True)
    product_name = db.Column('Prod Name', db.String(200))
    manufacturer_name = db.Column('Manufacturer Name', db.String(200))
    manufactured_date = db.Column('Manufactured Date', db.Date)
    expiry_date = db.Column('Expiry Date', db.Date)
    stocking_date = db.Column('Stocking Date', db.Date)
    mrp = db.Column('MRP', db.Numeric(10, 2))
    price = db.Column('Price', db.Numeric(10, 2))
    quantity = db.Column('Quantity', db.Integer)
    transaction_date = db.Column('Transaction Date', db.Date)
    stock = db.Column('Stock', db.Integer)

class ExpiryAlert(db.Model):
    __tablename__ = 'expiry_alerts'
    alert_id = db.Column('Alert_ID', db.Integer, primary_key=True)
    product_id = db.Column('Prod_ID', db.String(20), db.ForeignKey('products.Prod ID'))
    product_name = db.Column('Prod_Name', db.String(200))
    message = db.Column('Message', db.Text)
    alert_date = db.Column('Alert_Date', db.Date)

class WasteLog(db.Model):
    __tablename__ = 'waste_log'
    waste_id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column('Prod ID', db.String(20), db.ForeignKey('products.Prod ID'))
    quantity_wasted = db.Column(db.Integer)
    unit_cost = db.Column(db.Numeric(10, 2))
    total_value = db.Column(db.Numeric(10, 2))
    waste_cause_id = db.Column(db.Integer, db.ForeignKey('waste_causes.cause_id'))
    waste_date = db.Column(db.Date)
    expiry_date = db.Column(db.Date)
    logged_by = db.Column(db.String(50))
    logged_at = db.Column(db.DateTime)
    notes = db.Column(db.Text)

class Sale(db.Model):
    __tablename__ = 'sales'
    id = db.Column(db.Integer, primary_key=True) 
    sale_id = db.Column(db.Integer)
    product_id = db.Column(db.String(20), db.ForeignKey('products.Prod ID'))
    quantity_sold = db.Column(db.Integer)
    unit_price = db.Column(db.Numeric(10, 2))
    total_value = db.Column(db.Numeric(10, 2))
    sale_date = db.Column(db.DateTime)
    customer_type = db.Column(db.String(50))
    payment_method = db.Column(db.String(50))
    sold_by = db.Column(db.String(50), db.ForeignKey('users.username'))
    subtotal = db.Column(db.Numeric(10, 2))
    discount_applied = db.Column(db.Numeric(10, 2))
    tax_collected = db.Column(db.Numeric(10, 2))
    final_total = db.Column(db.Numeric(10, 2))
    discount_percent = db.Column(db.Numeric(5, 2))

class Order(db.Model):
    __tablename__ = 'orders'
    order_id = db.Column(db.Integer, primary_key=True)
    supplier_name = db.Column(db.String(200))
    product_id = db.Column(db.String(20), db.ForeignKey('products.Prod ID'))
    quantity_ordered = db.Column(db.Integer)
    unit_price = db.Column(db.Numeric(10, 2))
    total_value = db.Column(db.Numeric(10, 2))
    order_date = db.Column(db.DateTime)
    expected_delivery_date = db.Column(db.Date)
    actual_delivery_date = db.Column(db.Date)
    status = db.Column(db.String(20))
    ordered_by = db.Column(db.String(50), db.ForeignKey('users.username'))
    notes = db.Column(db.Text)

class User(db.Model):
    __tablename__ = 'users'
    user_id = db.Column('id', db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    phone = db.Column(db.String(20), unique=True)
    password = db.Column(db.String(500))
    role = db.Column(db.String(50))

class WasteCause(db.Model):
    __tablename__ = 'waste_causes'
    cause_id = db.Column(db.Integer, primary_key=True)
    cause_name = db.Column(db.String(100))
    cause_description = db.Column(db.String(255))
    is_active = db.Column(db.Boolean)

class InventoryTransaction(db.Model):
    __tablename__ = 'inventory_transactions'
    transaction_id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.String(20), db.ForeignKey('products.Prod ID'))
    transaction_type = db.Column(db.String(20))
    quantity = db.Column(db.Integer)
    transaction_date = db.Column(db.DateTime)
    reference_id = db.Column(db.Integer)
    reference_type = db.Column(db.String(50))
    performed_by = db.Column(db.String(50), db.ForeignKey('users.username'))
    notes = db.Column(db.Text)

# ============ PMS_F_003 INTEGRATION ROUTES ============

@app.route('/api/system/remove-expired', methods=['POST'])
@role_required(['staff', 'manager'])
def remove_expired_products():
    try:
        inventory_db.remove_expired()
        return jsonify({'success': True, 'message': 'Expired products removed successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/staff/consume-stock', methods=['POST'])
@role_required(['staff', 'manager'])
def consume_stock():
    try:
        data = request.get_json()
        prod_id = data.get('product_id')
        quantity = int(data.get('quantity'))
        policy = data.get('policy', 'FIFO').upper()
        
        consumed = inventory_db.consume_stock(prod_id, quantity, policy)
        
        return jsonify({
            'success': True,
            'message': f'{policy} transaction successful',
            'consumed': [{'product_id': pid, 'quantity': qty} for pid, qty in consumed]
        })
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except RuntimeError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/staff/stock-detail/<prod_id>')
@role_required(['staff', 'manager'])
def get_stock_detail(prod_id):
    try:
        rows = inventory_db.show_stock(prod_id)
        
        stock_data = [{
            'product_id': row['Prod ID'],
            'product_name': row['Prod Name'],
            'quantity': row['Quantity'],
            'expiry_date': row['Expiry Date'].strftime('%Y-%m-%d') if row['Expiry Date'] else None,
            'stocking_date': row['Stocking Date'].strftime('%Y-%m-%d') if row['Stocking Date'] else None
        } for row in rows]
        
        return jsonify(stock_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============ CORE APPLICATION ROUTES ============

@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    role = session.get('user_role')
    if role == 'staff':
        return redirect(url_for('staff_dashboard')) 
    elif role == 'manager':
        return redirect(url_for('manager_dashboard'))
    else:
        return redirect(url_for('staff_dashboard')) 

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.password == password:
            session['user_id'] = user.user_id
            session['username'] = user.username
            session['user_role'] = user.role
            
            next_url = request.args.get('next') or url_for('index')
            return redirect(next_url)
        else:
            return render_template('login.html', error='Invalid username or password')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        phone = request.form.get('phone')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        role = request.form.get('role', 'staff')
        
        if password != confirm_password:
            return render_template('signup.html', error='Passwords do not match')
        
        if User.query.filter_by(username=username).first():
            return render_template('signup.html', error='Username already exists')
        
        if User.query.filter_by(email=email).first():
            return render_template('signup.html', error='Email already registered')

        if User.query.filter_by(phone=phone).first():
            return render_template('signup.html', error='Phone number already registered')
        
        new_user = User(
            username=username,
            email=email,
            phone=phone,
            password=password,
            role=role
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        return render_template('login.html', success='Account created successfully! Please login.')
    
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/set_role/<role>')
def set_role(role):
    if role not in ['staff', 'manager']:
        return "Invalid role", 400

    test_username = f'test_{role}'
    
    user = User.query.filter_by(username=test_username).first()
    
    if not user:
        demo_phones = {
            'staff': '0000000001',
            'manager': '0000000002'
        }
        
        user = User(
            username=test_username,
            email=f'{test_username}@marketman.com',
            phone=demo_phones.get(role),
            password='password',
            role=role
        )
        db.session.add(user)
        db.session.commit()
        user = User.query.filter_by(username=test_username).first()

    session['user_id'] = user.user_id
    session['username'] = user.username
    session['user_role'] = user.role
    
    return redirect(url_for('index'))

# ============ STAFF ROUTES (INVENTORY & POS) ============

@app.route('/dashboard/staff')
@role_required(['staff', 'manager'])
def staff_dashboard():
    try:
        inventory_db.remove_expired()
    except:
        pass
    return render_template('cashier.html') 

@app.route('/dashboard/staff/inventory')
@role_required(['staff', 'manager'])
def staff_inventory_dashboard():
    return render_template('staff_dashboard.html')

@app.route('/api/staff/inventory')
@role_required(['staff', 'manager'])
def staff_inventory():
    products = Product.query.all()
    inventory_data = [{
        'id': p.product_id,
        'name': p.product_name,
        'category': p.manufacturer_name,
        'quantity': p.quantity,
        'expiry_date': p.expiry_date.strftime('%Y-%m-%d') if p.expiry_date else None,
        'value': float(p.price) if p.price else 0,
        'mrp': float(p.mrp) if p.mrp else 0,
        'manufactured_date': p.manufactured_date.strftime('%Y-%m-%d') if p.manufactured_date else None
    } for p in products]
    return jsonify(inventory_data)

@app.route('/api/staff/search-product/<query>')
@role_required(['staff', 'manager'])
def search_product(query):
    try:
        clean_query = query.strip()
        search_pattern = f'%{clean_query}%'
        
        products = Product.query.filter(
            (Product.product_id.ilike(clean_query)) | 
            (Product.product_name.ilike(search_pattern))
        ).limit(10).all()
            
        if not products:
            return jsonify({'success': False, 'error': 'Product not found'}), 404

        product_data = [{
            'id': p.product_id,
            'name': p.product_name,
            'price': float(p.price),
            'stock': p.quantity
        } for p in products]

        return jsonify({'success': True, 'products': product_data})

    except Exception as e:
        return jsonify({'success': False, 'error': 'Server error during search'}), 500

@app.route('/api/staff/add-product', methods=['POST'])
@role_required(['staff', 'manager'])
def add_product():
    try:
        data = request.get_json()
        
        if Product.query.filter_by(product_id=data['product_id']).first():
            return jsonify({'success': False, 'error': 'Product ID already exists'}), 400
        
        new_product = Product(
            product_id=data['product_id'],
            product_name=data['product_name'],
            manufacturer_name=data['manufacturer_name'],
            manufactured_date=datetime.strptime(data['manufactured_date'], '%Y-%m-%d').date() if data.get('manufactured_date') else None,
            expiry_date=datetime.strptime(data['expiry_date'], '%Y-%m-%d').date() if data.get('expiry_date') else None,
            stocking_date=datetime.now().date(),
            mrp=float(data['mrp']),
            price=float(data['price']),
            quantity=int(data['quantity']),
            transaction_date=datetime.now().date(),
            stock=int(data['quantity'])
        )
        
        db.session.add(new_product)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Product added successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/staff/update-product/<product_id>', methods=['PUT'])
@role_required(['staff', 'manager'])
def update_product(product_id):
    try:
        data = request.get_json()
        
        product_to_update = Product.query.filter_by(product_id=product_id).first()
        
        if not product_to_update:
            return jsonify({'success': False, 'error': f'Product ID {product_id} not found'}), 404

        for key, value in data.items():
            if hasattr(product_to_update, key):
                if key in ['manufactured_date', 'expiry_date'] and value:
                    setattr(product_to_update, key, datetime.strptime(value, '%Y-%m-%d').date())
                elif key in ['mrp', 'price']:
                    setattr(product_to_update, key, float(value))
                elif key in ['quantity', 'stock']:
                     setattr(product_to_update, key, int(value))
                elif key in ['product_name', 'manufacturer_name']:
                    setattr(product_to_update, key, value)
            
        db.session.commit()
        
        return jsonify({'success': True, 'message': f'Product {product_id} updated successfully'})
    
    except ValueError:
        db.session.rollback()
        return jsonify({'success': False, 'error': 'Invalid number or date format in input data.'}), 400
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/staff/expiry-alerts')
@role_required(['staff', 'manager'])
def staff_expiry_alerts():
    try:
        conn = inventory_db.connect()
        cur = conn.cursor(dictionary=True)
        
        cur.execute("""
            SELECT 
                `Prod ID` as product_id,
                `Prod Name` as product_name,
                `Manufacturer Name` as manufacturer_name,
                `Quantity`,
                `Expiry Date` as expiry_date,
                DATEDIFF(`Expiry Date`, CURDATE()) AS days_until_expiry
            FROM products
            WHERE DATEDIFF(`Expiry Date`, CURDATE()) BETWEEN 1 AND 30
            ORDER BY days_until_expiry ASC
        """)
        alerts = cur.fetchall()
        cur.close()
        
        alerts_data = []
        for alert in alerts:
            days_left = alert['days_until_expiry']
            message = f"ℹ️ Notice: Expires in {days_left} days"
            if days_left <= 7:
                message = f"⚠️ URGENT: Expires in {days_left} days"
            elif days_left <= 14:
                message = f"⚠️ WARNING: Expires in {days_left} days"

            alerts_data.append({
                'id': alert['product_id'],
                'name': alert['product_name'],
                'category': alert['manufacturer_name'],
                'quantity': alert['Quantity'],
                'expiry_date': alert['expiry_date'].strftime('%Y-%m-%d') if alert['expiry_date'] else 'N/A',
                'days_until_expiry': days_left,
                'message': message
            })
        
        return jsonify(alerts_data)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/staff/today-stats')
@role_required(['staff', 'manager'])
def staff_today_stats():
    today = datetime.now().date()
    
    total_sales = db.session.query(db.func.coalesce(db.func.sum(Sale.final_total), 0)).filter(
        db.func.date(Sale.sale_date) == today, Sale.subtotal.isnot(None)
    ).scalar() or 0
    
    transaction_count = db.session.query(Sale.sale_id).filter(
        db.func.date(Sale.sale_date) == today, Sale.subtotal.isnot(None)
    ).group_by(Sale.sale_id).count()
    
    items_sold = db.session.query(db.func.coalesce(db.func.sum(Sale.quantity_sold), 0)).filter(
        db.func.date(Sale.sale_date) == today
    ).scalar() or 0
    
    return jsonify({
        'total_sales': float(total_sales),
        'transaction_count': transaction_count,
        'items_sold': int(items_sold)
    })

# --- QR CODE SCANNER ROUTES ---

@app.route('/api/staff/scan-qr-webcam', methods=['POST'])
@role_required(['staff', 'manager'])
def scan_qr_webcam():
    try:
        data = request.get_json()
        if 'image' not in data:
            return jsonify({'success': False, 'error': 'No image data provided'}), 400
        
        image_data = data['image'].split(',')[1]
        image_bytes = base64.b64decode(image_data)
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        detector = cv2.QRCodeDetector()
        qr_data, points, _ = detector.detectAndDecode(frame)
        
        if not qr_data:
            return jsonify({'success': False, 'error': 'No QR code detected in image'})

        return find_product_from_qr(qr_data)
            
    except Exception as e:
        return jsonify({'success': False, 'error': 'Error processing image'}), 500

@app.route('/api/staff/scan-qr-upload', methods=['POST'])
@role_required(['staff', 'manager'])
def scan_qr_upload():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        file_bytes = np.frombuffer(file.read(), np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        
        detector = cv2.QRCodeDetector()
        qr_data, points, _ = detector.detectAndDecode(img)
        
        if not qr_data:
            return jsonify({'success': False, 'error': 'No QR code detected in image'})

        return find_product_from_qr(qr_data)
            
    except Exception as e:
        return jsonify({'success': False, 'error': 'Error processing uploaded file'}), 500

def find_product_from_qr(qr_data):
    try:
        parsed_data = json.loads(qr_data)
    except (json.JSONDecodeError, TypeError):
        try:
            parsed_data = ast.literal_eval(qr_data)
        except (ValueError, SyntaxError):
            parsed_data = {'Prod_ID': qr_data.strip()}
    
    product_id = None
    if isinstance(parsed_data, dict):
        product_id = parsed_data.get('Prod_ID') or parsed_data.get('product_id') or parsed_data.get('id')
    else:
        product_id = str(parsed_data).strip()
    
    if not product_id:
        return jsonify({'success': False, 'error': 'No product ID found in QR code'}), 400
    
    product = Product.query.filter_by(product_id=product_id).first()
    
    if product:
        return jsonify({
            'success': True,
            'product': {
                'id': product.product_id,
                'name': product.product_name,
                'price': float(product.price) if product.price else 0,
                'stock': product.quantity
            }
        })
    else:
        return jsonify({'success': False, 'error': f'Product {product_id} not found'}), 404

@app.route('/api/staff/process-sale', methods=['POST'])
@role_required(['staff', 'manager'])
def process_sale():
    data = request.get_json()
    items = data.get('items', [])
    payment_method = data.get('payment_method')

    if not items:
        return jsonify({'success': False, 'error': 'No items in the bill'}), 400

    try:
        subtotal = float(data.get('subtotal', 0.0))
        discount = float(data.get('discount', 0.0))
        tax = float(data.get('tax', 0.0))
        total = float(data.get('total', 0.0))
        discount_percent = float(data.get('discount_percent', 0.0))
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': 'Invalid financial data.'}), 400

    current_time = datetime.now()
    sold_by_user = session.get('username', 'system')

    try:
        max_sale_id = db.session.query(db.func.max(Sale.sale_id)).scalar()
        new_sale_id = (max_sale_id or 0) + 1
        
        for index, item in enumerate(items):
            prod_id = item['id']
            quantity_to_consume = int(item['quantity'])
            
            consumed_details = inventory_db.consume_stock(prod_id, quantity_to_consume, 'FEFO')
            total_consumed_quantity = sum(c[1] for c in consumed_details)

            if total_consumed_quantity < quantity_to_consume:
                 raise RuntimeError(f"Stock error for {prod_id}: Not enough stock.")

            db.session.add(Sale(
                sale_id=new_sale_id,
                product_id=prod_id,
                quantity_sold=quantity_to_consume,
                unit_price=float(item['price']),
                total_value=float(item['price']) * quantity_to_consume,
                sale_date=current_time,
                customer_type='Retail', 
                payment_method=payment_method,
                sold_by=sold_by_user,
                subtotal=subtotal if index == 0 else None,
                discount_applied=discount if index == 0 else None,
                tax_collected=tax if index == 0 else None,
                final_total=total if index == 0 else None,
                discount_percent=discount_percent if index == 0 else None
            ))
            
            db.session.add(InventoryTransaction(
                product_id=prod_id,
                transaction_type='SALE',
                quantity=-quantity_to_consume,
                transaction_date=current_time,
                reference_id=new_sale_id,
                reference_type='Sale',
                performed_by=sold_by_user
            ))
            
        db.session.commit()
        
        return jsonify({
            'success': True, 'message': 'Sale processed successfully', 'sale_id': new_sale_id,
            'items': items, 'payment_method': payment_method, 'subtotal': subtotal,
            'discount': discount, 'tax': tax, 'total': total, 'discount_percent': discount_percent
        })

    except RuntimeError as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': 'Server error during sale processing'}), 500

@app.route('/api/staff/receipt/<int:sale_id>')
@role_required(['staff', 'manager'])
def get_receipt(sale_id):
    item_records = Sale.query.filter_by(sale_id=sale_id).all()
    if not item_records:
        return jsonify({'error': 'Sale not found'}), 404
        
    main_sale_record = next((r for r in item_records if r.subtotal is not None), item_records[0])
    
    items_data = []
    for item_sale in item_records:
        product = Product.query.filter_by(product_id=item_sale.product_id).first()
        items_data.append({
            'id': item_sale.product_id,
            'name': product.product_name if product else 'Unknown Product',
            'price': float(item_sale.unit_price),
            'quantity': item_sale.quantity_sold
        })
        
    calculated_subtotal = sum(i['price'] * i['quantity'] for i in items_data)

    return jsonify({
        'success': True,
        'sale_id': main_sale_record.sale_id,
        'sale_date': main_sale_record.sale_date.isoformat(),
        'items': items_data,
        'payment_method': main_sale_record.payment_method,
        'subtotal': float(main_sale_record.subtotal or calculated_subtotal),
        'discount': float(main_sale_record.discount_applied or 0.0),
        'tax': float(main_sale_record.tax_collected or 0.0),
        'total': float(main_sale_record.final_total or calculated_subtotal),
        'discount_percent': float(main_sale_record.discount_percent or 0.0)
    })

# ============ WASTE MANAGEMENT ROUTES ============

@app.route('/api/staff/waste-causes')
@role_required(['staff', 'manager'])
def get_waste_causes():
    try:
        causes = waste_db.get_waste_causes()
        return jsonify([{'cause_id': c['cause_id'], 'cause_name': c['cause_name'], 'cause_description': c['cause_description']} for c in causes])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/staff/log-waste', methods=['POST'])
@role_required(['staff', 'manager'])
def log_waste():
    try:
        data = request.get_json()
        waste_id = waste_db.log_waste(
            prod_id=data.get('product_id'),
            quantity=int(data.get('quantity')),
            cause_id=int(data.get('cause_id')),
            notes=data.get('notes', '').strip() or None,
            logged_by=session.get('username', 'system')
        )
        
        product = Product.query.filter_by(product_id=data.get('product_id')).first()
        
        return jsonify({
            'success': True, 'message': 'Waste logged successfully', 'waste_id': waste_id,
            'product_name': product.product_name if product else data.get('product_id'),
            'remaining_quantity': product.quantity if product else 0
        })
        
    except (ValueError, Exception) as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/staff/recent-waste')
@role_required(['staff', 'manager'])
def get_recent_waste():
    recent_waste = db.session.query(
        WasteLog, Product.product_name, WasteCause.cause_name
    ).join(Product, WasteLog.product_id == Product.product_id
    ).join(WasteCause, WasteLog.waste_cause_id == WasteCause.cause_id
    ).order_by(WasteLog.logged_at.desc()).limit(5).all()
    
    return jsonify([{
        'waste_id': w.WasteLog.waste_id, 'product_name': w.product_name,
        'quantity': w.WasteLog.quantity_wasted, 'cause': w.cause_name,
        'total_value': float(w.WasteLog.total_value),
        'logged_at': w.WasteLog.logged_at.strftime('%Y-%m-%d %H:%M'),
        'logged_by': w.WasteLog.logged_by
    } for w in recent_waste])

@app.route('/api/staff/waste-summary')
@role_required(['staff', 'manager'])
def get_waste_summary():
    today = datetime.now().date()
    week_start = today - timedelta(days=7)
    
    today_waste = db.session.query(db.func.coalesce(db.func.sum(WasteLog.total_value), 0)).filter(WasteLog.waste_date == today).scalar() or 0
    week_waste = db.session.query(db.func.coalesce(db.func.sum(WasteLog.total_value), 0)).filter(WasteLog.waste_date >= week_start).scalar() or 0
    
    waste_by_cause = db.session.query(
        WasteCause.cause_name, db.func.sum(WasteLog.total_value).label('total')
    ).join(WasteLog, WasteCause.cause_id == WasteLog.waste_cause_id
    ).filter(WasteLog.waste_date >= week_start).group_by(WasteCause.cause_name).all()
    
    return jsonify({
        'today': float(today_waste), 'week': float(week_waste),
        'by_cause': [{'cause': w.cause_name, 'total': float(w.total)} for w in waste_by_cause]
    })

# ============ MANAGER DASHBOARD ROUTES ============

@app.route('/dashboard/manager')
@role_required(['manager'])
def manager_dashboard():
    return render_template('manager_dashboard.html')

@app.route('/api/manager/sales')
@role_required(['manager'])
def manager_sales():
    today = datetime.now()
    week_start = today - timedelta(days=7)
    
    today_sales = db.session.query(db.func.coalesce(db.func.sum(Sale.final_total), 0)).filter(
        db.func.date(Sale.sale_date) == today.date(), Sale.subtotal.isnot(None)
    ).scalar() or 0
    
    week_sales = db.session.query(db.func.coalesce(db.func.sum(Sale.final_total), 0)).filter(
        Sale.sale_date >= week_start, Sale.subtotal.isnot(None)
    ).scalar() or 0
    
    daily_sales = db.session.query(
        db.func.date(Sale.sale_date).label('date'), db.func.sum(Sale.final_total).label('total')
    ).filter(Sale.sale_date >= week_start, Sale.subtotal.isnot(None)
    ).group_by(db.func.date(Sale.sale_date)).order_by('date').all()
    
    return jsonify({
        'today': float(today_sales), 'week': float(week_sales),
        'daily': [{'date': s.date.strftime('%m-%d'), 'total': float(s.total)} for s in daily_sales]
    })

@app.route('/api/manager/recent_sales')
@role_required(['manager'])
def manager_recent_sales():
    recent_sales = db.session.query(Sale, Product.product_name).join(
        Product, Sale.product_id == Product.product_id
    ).order_by(Sale.sale_date.desc()).limit(10).all()
    
    return jsonify([{
        'product_name': product_name, 'sale_date': sale.sale_date.strftime('%Y-%m-%d'),
        'quantity': sale.quantity_sold, 'value': float(sale.total_value)
    } for sale, product_name in recent_sales])

@app.route('/api/manager/orders')
@role_required(['manager'])
def manager_orders():
    pending_orders = Order.query.filter_by(status='pending').all()
    
    return jsonify([{
        'id': o.order_id, 'supplier': o.supplier_name, 'product': o.product_id,
        'quantity': o.quantity_ordered, 'value': float(o.total_value),
        'delivery_date': o.expected_delivery_date.strftime('%m/%d') if o.expected_delivery_date else 'N/A',
        'status': o.status
    } for o in pending_orders])

@app.route('/api/manager/cogs')
@role_required(['manager'])
def manager_cogs():
    week_start = datetime.now() - timedelta(days=7)
    
    weekly_data = []
    for i in range(7):
        day = week_start + timedelta(days=i)
        day_sales = db.session.query(db.func.coalesce(db.func.sum(Sale.final_total), 0)).filter(
            db.func.date(Sale.sale_date) == day.date(), Sale.subtotal.isnot(None)
        ).scalar() or 0
        
        weekly_data.append({'period': day.strftime('%m/%d'), 'cogs': float(day_sales) * 0.65})
    
    total_sales = sum(float(d['cogs']) / 0.65 for d in weekly_data if 0.65 > 0)
    total_cogs = sum(d['cogs'] for d in weekly_data)
    
    return jsonify({
        'data': weekly_data,
        'summary': {'total_cogs': total_cogs, 'total_sales': total_sales,
                    'cogs_percentage': (total_cogs / total_sales * 100) if total_sales > 0 else 0}
    })

@app.route('/api/manager/waste-detailed')
@role_required(['manager'])
def manager_waste_detailed():
    month_start = datetime.now() - timedelta(days=30)
    
    today_waste = db.session.query(db.func.coalesce(db.func.sum(WasteLog.total_value), 0)).filter(
        db.func.date(WasteLog.waste_date) == datetime.now().date()
    ).scalar() or 0
    
    week_waste = db.session.query(db.func.coalesce(db.func.sum(WasteLog.total_value), 0)).filter(
        WasteLog.waste_date >= datetime.now().date() - timedelta(days=7)
    ).scalar() or 0
    
    month_waste = db.session.query(db.func.coalesce(db.func.sum(WasteLog.total_value), 0)).filter(
        WasteLog.waste_date >= month_start
    ).scalar() or 0
    
    waste_by_cause = db.session.query(
        WasteCause.cause_name, db.func.count(WasteLog.waste_id).label('count'),
        db.func.sum(WasteLog.total_value).label('total')
    ).join(WasteLog, WasteCause.cause_id == WasteLog.waste_cause_id
    ).filter(WasteLog.waste_date >= month_start).group_by(WasteCause.cause_name).all()
    
    top_wasted = db.session.query(
        Product.product_name, db.func.sum(WasteLog.quantity_wasted).label('total_qty'),
        db.func.sum(WasteLog.total_value).label('total_value')
    ).join(WasteLog, Product.product_id == WasteLog.product_id
    ).filter(WasteLog.waste_date >= month_start).group_by(Product.product_name
    ).order_by(db.desc('total_value')).limit(10).all()
    
    return jsonify({
        'today': float(today_waste), 'week': float(week_waste), 'month': float(month_waste),
        'by_cause': [{'cause': w.cause_name, 'count': w.count, 'total': float(w.total)} for w in waste_by_cause],
        'top_products': [{'name': p.product_name, 'quantity': int(p.total_qty), 'value': float(p.total_value)} for p in top_wasted]
    })

# ============ MANAGER SALES REPORTS ROUTES ============

@app.route('/dashboard/manager/sales-reports')
@role_required(['manager'])
def manager_sales_reports():
    return render_template('manager_sales_reports.html')

@app.route('/api/manager/sales-reports')
@role_required(['manager'])
def get_sales_reports():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    product_id = request.args.get('product_id')
    sold_by = request.args.get('sold_by')
    
    query = db.session.query(
        Sale.sale_id,
        Sale.product_id,
        Product.product_name,
        Sale.quantity_sold,
        Sale.unit_price,
        Sale.total_value,
        Sale.sale_date,
        Sale.customer_type,
        Sale.payment_method,
        Sale.sold_by,
        Sale.subtotal,
        Sale.discount_applied,
        Sale.tax_collected,
        Sale.final_total,
        Sale.discount_percent
    ).join(Product, Sale.product_id == Product.product_id)
    
    if start_date:
        query = query.filter(db.func.date(Sale.sale_date) >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        query = query.filter(db.func.date(Sale.sale_date) <= datetime.strptime(end_date, '%Y-%m-%d').date())
    if product_id:
        query = query.filter(Sale.product_id.ilike(f'%{product_id}%'))
    if sold_by:
        query = query.filter(Sale.sold_by.ilike(f'%{sold_by}%'))
    
    sales = query.order_by(Sale.sale_date.desc()).all()
    
    sales_data = []
    for sale in sales:
        sales_data.append({
            'sale_id': sale.sale_id,
            'product_id': sale.product_id,
            'product_name': sale.product_name,
            'quantity_sold': sale.quantity_sold,
            'unit_price': float(sale.unit_price) if sale.unit_price else 0,
            'total_value': float(sale.total_value) if sale.total_value else 0,
            'sale_date': sale.sale_date.strftime('%Y-%m-%d %H:%M:%S'),
            'customer_type': sale.customer_type,
            'payment_method': sale.payment_method,
            'sold_by': sale.sold_by,
            'subtotal': float(sale.subtotal) if sale.subtotal else None,
            'discount_applied': float(sale.discount_applied) if sale.discount_applied else None,
            'tax_collected': float(sale.tax_collected) if sale.tax_collected else None,
            'final_total': float(sale.final_total) if sale.final_total else None,
            'discount_percent': float(sale.discount_percent) if sale.discount_percent else None
        })
    
    return jsonify(sales_data)

@app.route('/api/manager/sales-summary')
@role_required(['manager'])
def get_sales_summary():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = db.session.query(Sale).filter(Sale.subtotal.isnot(None))
    
    if start_date:
        query = query.filter(db.func.date(Sale.sale_date) >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        query = query.filter(db.func.date(Sale.sale_date) <= datetime.strptime(end_date, '%Y-%m-%d').date())
    
    total_sales = db.session.query(
        db.func.coalesce(db.func.sum(Sale.final_total), 0)
    ).filter(Sale.subtotal.isnot(None))
    
    if start_date:
        total_sales = total_sales.filter(db.func.date(Sale.sale_date) >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        total_sales = total_sales.filter(db.func.date(Sale.sale_date) <= datetime.strptime(end_date, '%Y-%m-%d').date())
    
    total_sales = total_sales.scalar() or 0
    
    transaction_count = db.session.query(Sale.sale_id).filter(Sale.subtotal.isnot(None))
    if start_date:
        transaction_count = transaction_count.filter(db.func.date(Sale.sale_date) >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        transaction_count = transaction_count.filter(db.func.date(Sale.sale_date) <= datetime.strptime(end_date, '%Y-%m-%d').date())
    transaction_count = transaction_count.group_by(Sale.sale_id).count()
    
    total_items = db.session.query(db.func.coalesce(db.func.sum(Sale.quantity_sold), 0))
    if start_date:
        total_items = total_items.filter(db.func.date(Sale.sale_date) >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        total_items = total_items.filter(db.func.date(Sale.sale_date) <= datetime.strptime(end_date, '%Y-%m-%d').date())
    total_items = total_items.scalar() or 0
    
    avg_transaction = float(total_sales) / transaction_count if transaction_count > 0 else 0
    
    top_products_query = db.session.query(
        Product.product_name,
        db.func.sum(Sale.quantity_sold).label('total_quantity'),
        db.func.sum(Sale.total_value).label('total_value')
    ).join(Product, Sale.product_id == Product.product_id)
    
    if start_date:
        top_products_query = top_products_query.filter(db.func.date(Sale.sale_date) >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        top_products_query = top_products_query.filter(db.func.date(Sale.sale_date) <= datetime.strptime(end_date, '%Y-%m-%d').date())
    
    top_products = top_products_query.group_by(Product.product_name).order_by(db.desc('total_value')).limit(5).all()
    
    return jsonify({
        'total_sales': float(total_sales),
        'transaction_count': transaction_count,
        'total_items': int(total_items),
        'avg_transaction': float(avg_transaction),
        'top_products': [{
            'name': p.product_name,
            'quantity': int(p.total_quantity),
            'value': float(p.total_value)
        } for p in top_products]
    })

@app.route('/api/manager/export-sales', methods=['GET'])
@role_required(['manager'])
def export_sales_data():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = db.session.query(
        Sale.sale_id,
        Sale.product_id,
        Product.product_name,
        Sale.quantity_sold,
        Sale.unit_price,
        Sale.total_value,
        Sale.sale_date,
        Sale.payment_method,
        Sale.sold_by
    ).join(Product, Sale.product_id == Product.product_id)
    
    if start_date:
        query = query.filter(db.func.date(Sale.sale_date) >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        query = query.filter(db.func.date(Sale.sale_date) <= datetime.strptime(end_date, '%Y-%m-%d').date())
    
    sales = query.order_by(Sale.sale_date.desc()).all()
    
    si = StringIO()
    writer = csv.writer(si)
    
    writer.writerow(['Sale ID', 'Product ID', 'Product Name', 'Quantity', 'Unit Price', 'Total Value', 'Sale Date', 'Payment Method', 'Sold By'])
    
    for sale in sales:
        writer.writerow([
            sale.sale_id,
            sale.product_id,
            sale.product_name,
            sale.quantity_sold,
            float(sale.unit_price) if sale.unit_price else 0,
            float(sale.total_value) if sale.total_value else 0,
            sale.sale_date.strftime('%Y-%m-%d %H:%M:%S'),
            sale.payment_method,
            sale.sold_by
        ])
    
    output = si.getvalue()
    si.close()
    
    return Response(
        output,
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename=sales_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'}
    )

if __name__ == '__main__':
    with app.app_context():
        try:
            print("Initializing waste management tables...")
            waste_db.initialize_waste_tables()
            print("✅ Waste tables initialized")
        except Exception as e:
            print(f"⚠️ Warning: Could not initialize waste tables: {e}")
    app.run(debug=True)