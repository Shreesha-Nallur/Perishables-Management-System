from flask import Flask, jsonify, request
import mysql.connector
import cv2
import datetime
import json
import ast
import os
import cv2
import base64
import numpy as np

app = Flask(__name__)

# Only connect to the database if not in testing mode
if os.getenv("FLASK_ENV") != "testing":
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="my3qlPassword",
        database="inventory"
    )
    cursor = db.cursor(dictionary=True)
else:
    db = None
    cursor = None



# --- QR CODE READER FROM LIVE WEBCAM ---
def scan_qr_live():
    cam = cv2.VideoCapture(0)
    detector = cv2.QRCodeDetector()
    print("📷 Scanning for QR codes... Press 'q' to quit.\n")

    while True:
        ret, frame = cam.read()
        if not ret:
            break

        data, points, _ = detector.detectAndDecode(frame)

        if data:
            if points is not None:
                pts = points[0].astype(int)
                for i in range(len(pts)):
                    cv2.line(frame, tuple(pts[i]), tuple(pts[(i + 1) % len(pts)]), (0, 255, 0), 2)

            cv2.putText(frame, f"QR: {data}", (50, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

            cv2.imshow("QR Scanner", frame)
            print(f"✅ QR Data Decoded: {data}")

            cam.release()
            cv2.destroyAllWindows()

            try:
                qr_data = json.loads(data)
            except json.JSONDecodeError:
                try:
                    qr_data = ast.literal_eval(data)
                except Exception:
                    qr_data = {"Prod_ID": data.strip()}

            return qr_data

        cv2.imshow("QR Scanner", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cam.release()
    cv2.destroyAllWindows()
    print("❌ No QR code detected.")
    return None


# --- API: Get product by Prod_ID ---
@app.route('/product/<prod_id>', methods=['GET'])
def get_product(prod_id):
    cursor.execute("SELECT * FROM products WHERE `Prod ID` = %s", (prod_id,))
    product = cursor.fetchone()
    if product:
        return jsonify(product)
    else:
        return jsonify({"message": "Product not found"}), 404


# --- API: Update product ---
@app.route('/product/update/<prod_id>', methods=['POST'])
def update_product(prod_id):
    data = request.get_json()
    update_fields = []
    values = []

    for field, value in data.items():
        update_fields.append(f"`{field}` = %s")
        values.append(value)

    if not update_fields:
        return jsonify({"message": "No fields to update"}), 400

    values.append(datetime.date.today())
    values.append(prod_id)

    sql = f"""
    UPDATE products 
    SET {', '.join(update_fields)}, `Transaction Date` = %s
    WHERE `Prod ID` = %s
    """
    cursor.execute(sql, tuple(values))
    db.commit()
    return jsonify({"message": "✅ Product updated successfully"})

@app.route('/api/staff/scan-qr-webcam', methods=['POST'])
@role_required(['staff'])
def scan_qr_webcam():
    """
    Scan QR code from webcam
    This endpoint will be called from the frontend when user clicks "Scan QR"
    """
    try:
        # Get the image data from the request
        data = request.get_json()
        image_data = data.get('image')
        
        if not image_data:
            return jsonify({'success': False, 'error': 'No image data provided'}), 400
        
        # Decode base64 image
        image_data = image_data.split(',')[1] if ',' in image_data else image_data
        image_bytes = base64.b64decode(image_data)
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Try to detect and decode QR code
        detector = cv2.QRCodeDetector()
        qr_data, points, _ = detector.detectAndDecode(frame)
        
        if qr_data:
            # Parse QR data (could be JSON, dict string, or plain text)
            try:
                parsed_data = json.loads(qr_data)
            except json.JSONDecodeError:
                try:
                    parsed_data = ast.literal_eval(qr_data)
                except:
                    parsed_data = {'Prod_ID': qr_data.strip()}
            
            # Extract product ID
            product_id = None
            if isinstance(parsed_data, dict):
                product_id = parsed_data.get('Prod_ID') or parsed_data.get('product_id') or parsed_data.get('id')
            else:
                product_id = str(parsed_data).strip()
            
            if not product_id:
                return jsonify({'success': False, 'error': 'No product ID found in QR code'}), 400
            
            # Look up product in database
            product = Product.query.filter_by(product_id=product_id).first()
            
            if product:
                return jsonify({
                    'success': True,
                    'product': {
                        'id': product.product_id,
                        'name': product.product_name,
                        'price': float(product.price) if product.price else 0,
                        'stock': product.quantity,
                        'manufacturer': product.manufacturer_name,
                        'expiry_date': product.expiry_date.strftime('%Y-%m-%d') if product.expiry_date else None
                    }
                })
            else:
                return jsonify({
                    'success': False, 
                    'error': f'Product {product_id} not found in database'
                }), 404
        else:
            return jsonify({
                'success': False,
                'error': 'No QR code detected in image'
            }), 400
            
    except Exception as e:
        print(f"Error scanning QR code: {e}", file=sys.stderr)
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/staff/scan-qr-upload', methods=['POST'])
@role_required(['staff'])
def scan_qr_upload():
    """
    Scan QR code from uploaded image file
    """
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        # Read image file
        file_bytes = np.frombuffer(file.read(), np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        
        # Detect QR code
        detector = cv2.QRCodeDetector()
        qr_data, points, _ = detector.detectAndDecode(img)
        
        if qr_data:
            # Parse QR data
            try:
                parsed_data = json.loads(qr_data)
            except json.JSONDecodeError:
                try:
                    parsed_data = ast.literal_eval(qr_data)
                except:
                    parsed_data = {'Prod_ID': qr_data.strip()}
            
            # Extract product ID
            product_id = None
            if isinstance(parsed_data, dict):
                product_id = parsed_data.get('Prod_ID') or parsed_data.get('product_id') or parsed_data.get('id')
            else:
                product_id = str(parsed_data).strip()
            
            if not product_id:
                return jsonify({'success': False, 'error': 'No product ID found in QR code'}), 400
            
            # Look up product
            product = Product.query.filter_by(product_id=product_id).first()
            
            if product:
                return jsonify({
                    'success': True,
                    'product': {
                        'id': product.product_id,
                        'name': product.product_name,
                        'price': float(product.price) if product.price else 0,
                        'stock': product.quantity,
                        'manufacturer': product.manufacturer_name,
                        'expiry_date': product.expiry_date.strftime('%Y-%m-%d') if product.expiry_date else None
                    }
                })
            else:
                return jsonify({
                    'success': False,
                    'error': f'Product {product_id} not found'
                }), 404
        else:
            return jsonify({
                'success': False,
                'error': 'No QR code detected in image'
            }), 400
            
    except Exception as e:
        print(f"Error scanning uploaded QR: {e}", file=sys.stderr)
        return jsonify({'success': False, 'error': str(e)}), 500
    
# --- MAIN EXECUTION ---
if __name__ == '__main__':
    qr_data = scan_qr_live()

    if qr_data:
        prod_id = qr_data.get("Prod_ID") if isinstance(qr_data, dict) else str(qr_data).strip()
        print(f"\n🔍 Looking up product ID: {prod_id}")

        cursor.execute("SELECT * FROM products WHERE `Prod ID` = %s", (prod_id,))
        product = cursor.fetchone()

        if product:
            print("\n📦 Product Details:")
            for k, v in product.items():
                print(f"{k}: {v}")

            choice = input("\nDo you want to update this product? (y/n): ").lower()
            if choice == 'y':
                field = input("Enter field to update (e.g., Price, Quantity, Stock): ")
                value = input(f"Enter new value for {field}: ")

                sql = f"UPDATE products SET `{field}` = %s, `Transaction Date` = %s WHERE `Prod ID` = %s"
                cursor.execute(sql, (value, datetime.date.today(), prod_id))
                db.commit()
                print("✅ Product updated successfully.")
            else:
                print("ℹ️ No changes made.")
        else:
            print("❌ Product not found in database.")
    else:
        print("⚠️ No QR detected — exiting.")

    app.run(debug=True)
