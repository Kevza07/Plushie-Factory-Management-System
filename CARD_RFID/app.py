# =============================================================== #
# Project: Plushie Factory Management System.                     #
# RFID + DHT11.                                                   #
# Student: Kevin González Gutiérrez.                              #
# Date: 02/12/25.                                                 #
# =============================================================== #

# ----------------------------------
# --------- BOOKSTORES -------------
# ----------------------------------
import oracledb
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, send_file
from database.conexion import obtener_conexion
from datetime import datetime
import json
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib import colors
from PIL import Image
import csv
from flask import make_response
import os
import io

app = Flask(__name__)
app.secret_key = "super_secret_key_123"

# Auxiliary function to determine the return dashboard.
def get_user_dashboard():
    role = session.get("role")
    if role == "owner":
        return url_for("owner_dashboard")
    elif role == "employee":
        return url_for("employee_dashboard")
    return url_for("login")

# -----------------------------
# LOGIN.
# -----------------------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        login_input = request.form.get("username")
        password = request.form.get("password")

        conn = obtener_conexion()
        if conn is None:
            flash("Error connecting to database.", "danger")
            return redirect(url_for("login"))

        cursor = conn.cursor()

        cursor.execute("""
            SELECT username, password, role, full_name
            FROM users
            WHERE UPPER(username) = UPPER(:input) OR UPPER(email) = UPPER(:input)
        """, {"input": login_input})

        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user and user[1] == password:
            session["user"] = user[0]
            session["role"] = user[2].strip().lower()
            session["fullname"] = user[3]
            
            flash("Login successful!", "success")

            if session["role"] == "owner":
                return redirect(url_for("owner_dashboard"))
            else:
                return redirect(url_for("employee_dashboard"))
        else:
            flash("Invalid username or password.", "danger")

    return render_template("login.html")

# -----------------------------
# REGISTER.
# -----------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        fullname = request.form.get("fullname")
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        if not all([fullname, username, email, password, confirm_password]):
            flash("All fields are required.", "danger")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("register"))

        conn = obtener_conexion()
        if conn is None:
            flash("Error connecting to database.", "danger")
            return redirect(url_for("register"))

        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT COUNT(*)
                FROM users
                WHERE UPPER(username) = UPPER(:username) OR UPPER(email) = UPPER(:email)
            """, {"username": username, "email": email})
            
            if cursor.fetchone()[0] > 0:
                cursor.execute("SELECT username, email FROM users WHERE UPPER(username) = UPPER(:username) OR UPPER(email) = UPPER(:email)",
                                 {"username": username, "email": email})
                existing_user = cursor.fetchone()
                
                if existing_user[0].upper() == username.upper():
                    flash(f"The username '{username}' is already taken.", "danger")
                elif existing_user[1].upper() == email.upper():
                    flash(f"The email '{email}' is already registered.", "danger")
                else:
                    flash("Username or email is already registered.", "danger")

                return redirect(url_for("register"))
            
            cursor.execute("""
                INSERT INTO users (username, password, full_name, email, role)
                VALUES (:username, :password, :full_name, :email, 'employee')
            """, {"username": username, "password": password, "full_name": fullname, "email": email})

            conn.commit()
            
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for("login"))
            
        except oracledb.Error as e:
            conn.rollback()
            error_obj, = e.args
            flash(f"Database error during registration: {error_obj.message}", "danger")
            return redirect(url_for("register"))
            
        except Exception as e:
            conn.rollback()
            flash(f"An unexpected error occurred: {e}", "danger")
            return redirect(url_for("register"))
            
        finally:
            cursor.close()
            conn.close()

    return render_template("register.html")

# -----------------------------
# FORGOT PASSWORD.
# -----------------------------
@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        login_input = request.form.get("username_input")
        new_password = request.form.get("new_password")
        confirm_new_password = request.form.get("confirm_new_password")

        if not all([login_input, new_password, confirm_new_password]):
            flash("All fields are required.", "danger")
            return redirect(url_for("forgot_password"))

        if new_password != confirm_new_password:
            flash("New passwords do not match.", "danger")
            return redirect(url_for("forgot_password"))

        conn = obtener_conexion()
        if conn is None:
            flash("Error connecting to database.", "danger")
            return redirect(url_for("forgot_password"))
        
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT user_id
                FROM users
                WHERE UPPER(username) = UPPER(:input) OR UPPER(email) = UPPER(:input)
            """, {"input": login_input})
            
            user_id_result = cursor.fetchone()
            
            if not user_id_result:
                flash(f"The username or email '{login_input}' was not found.", "danger")
                return redirect(url_for("forgot_password"))

            cursor.execute("""
                UPDATE users
                SET password = :new_password
                WHERE user_id = :user_id
            """, {"new_password": new_password, "user_id": user_id_result[0]})

            conn.commit()
            
            flash("Password reset successfully! Please log in with your new password.", "success")
            return redirect(url_for("login"))

        except oracledb.Error as e:
            conn.rollback()
            error_obj, = e.args
            flash(f"Database error: {error_obj.message}", "danger")
            return redirect(url_for("forgot_password"))
            
        except Exception as e:
            conn.rollback()
            flash(f"An unexpected error occurred: {e}", "danger")
            return redirect(url_for("forgot_password"))
            
        finally:
            cursor.close()
            conn.close()
            
    return render_template("forgot_password.html")

# -----------------------------
# LOGOUT.
# -----------------------------
@app.route("/logout")
def logout():
    session.clear()
    flash("Session closed.", "info")
    return redirect(url_for("login"))

# -----------------------------
# OWNER DASHBOARD.
# -----------------------------
@app.route("/dashboard/owner")
def owner_dashboard():
    if session.get("role") != "owner":
        if session.get("role") == "employee":
            return redirect(url_for("employee_dashboard"))
        return redirect(url_for("login"))

    dht_data = {"temperature": 23.5, "humidity": 60, "status": "Normal"}

    sales_data = {
        'total_orders': 25,
        'total_revenue': 1520.75,
        'pending_orders': 5,
        'top_products': [
            {'name': 'Bear', 'quantity': 10},
            {'name': 'Rabbit', 'quantity': 7},
            {'name': 'Dog', 'quantity': 5},
        ]
    }

    inventory_data = {
        'total_products': 120,
        'low_stock': ['Bear', 'Rabbit', 'Dog']
    }

    production_data = {'completed': 50, 'pending': 10}

    monitoring_data = {"temperature": 23.5, "humidity": 60, "status": "Normal"}

    alerts_data = [
        {'message': 'Low stock on Bear', 'alert_type': 'Warning'},
        {'message': 'High temperature in warehouse', 'alert_type': 'Critical'}
    ]

    tickets_data = [
        {'subject': 'Broken plushie', 'status': 'Pending'},
        {'subject': 'Missing shipment', 'status': 'Resolved'}
    ]

    notices_data = [
        {'title': 'Holiday Schedule'},
        {'title': 'New Plushie Launch'}
    ]

    return render_template(
        "owner_dashboard.html",
        dht=dht_data,
        sales=sales_data,
        inventory=inventory_data,
        production=production_data,
        monitoring=monitoring_data,
        alerts=alerts_data,
        tickets=tickets_data,
        notices=notices_data
    )

# -----------------------------
# EMPLOYEE DASHBOARD.
# -----------------------------
@app.route("/dashboard/employee")
def employee_dashboard():
    if session.get("role") != "employee":
        return redirect(url_for("login"))

    username = session.get("user")
    conn = obtener_conexion()
    attendance_status = {"entry": "--", "exit": "--", "message": "Ready to scan or no recent activity."}
    
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT user_id FROM users WHERE username = :username", {"username": username})
            user_id = cursor.fetchone()[0]

            cursor.execute("""
                SELECT check_in, check_out
                FROM attendance
                WHERE user_id = :user_id 
                ORDER BY check_in DESC
                FETCH FIRST 1 ROW ONLY
            """, {"user_id": user_id})
            
            record = cursor.fetchone()

            if record:
                check_in, check_out = record
                
                attendance_status["entry"] = check_in.strftime("%H:%M:%S") if check_in else "--"
                
                if check_out:
                    attendance_status["exit"] = check_out.strftime("%H:%M:%S")
                    attendance_status["message"] = "Checked Out. Total time: CALCULATE_DURATION"
                else:
                    attendance_status["exit"] = "IN PROGRESS"
                    attendance_status["message"] = "Checked In. Don't forget to check out."
            
        except Exception as e:
            print(f"Error fetching employee attendance data: {e}")
            attendance_status["message"] = "Error fetching attendance data."
        finally:
            cursor.close()
            conn.close()

    return render_template("employee_dashboard.html", attendance_status=attendance_status)

# -----------------------------
# COMMON PAGES.
# -----------------------------
# -----------------------------
# API - REGISTER ATTENDANCE.
# -----------------------------
@app.route("/api/register_attendance", methods=["POST"])
def register_attendance():
    data = request.get_json()
    rfid_uid = data.get("rfid_uid")

    if not rfid_uid:
        return jsonify({"status": "error", "message": "RFID UID is missing"}), 400

    conn = obtener_conexion()
    if conn is None:
        return jsonify({"status": "error", "message": "Database connection error"}), 500

    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT user_id, full_name
            FROM users
            WHERE rfid_uid = :rfid_uid
        """, {"rfid_uid": rfid_uid})
        
        user_data = cursor.fetchone()

        if not user_data:
            message = f"SECURITY ALERT: Unauthorized RFID scan detected (UID: {rfid_uid})."
            create_alert(message, 'critical')
            session['rfid_message'] = {'category': 'danger', 'message': message}
            return jsonify({"status": "failure", "message": message}), 404
            
        user_id, full_name = user_data
        current_time = datetime.now()
        
        cursor.execute("""
            SELECT attendance_id, check_in
            FROM attendance
            WHERE user_id = :user_id
              AND TRUNC(check_in) = TRUNC(SYSDATE)
              AND check_out IS NULL
            ORDER BY check_in DESC
            FETCH FIRST 1 ROW ONLY
        """, {"user_id": user_id})

        current_record = cursor.fetchone()

        if current_record:
            attendance_id = current_record[0]
            
            cursor.execute("""
                UPDATE attendance
                SET check_out = :current_time
                WHERE attendance_id = :attendance_id
            """, {"current_time": current_time, "attendance_id": attendance_id})
            
            conn.commit()
            action = "Check-Out"
        else:
            cursor.execute("""
                INSERT INTO attendance (user_id, check_in)
                VALUES (:user_id, :current_time)
            """, {"user_id": user_id, "current_time": current_time})
            
            conn.commit()
            action = "Check-In"
            
        message = f"{full_name} registered successful {action} at {current_time.strftime('%H:%M:%S')}."
        
        session['rfid_message'] = {'category': 'success', 'message': message}
            
        return jsonify({"status": "success", "message": message, "action": action, "user": full_name}), 200

    except Exception as e:
        conn.rollback()
        error_message = f"Database error during RFID scan: {e}"
        session['rfid_message'] = {'category': 'danger', 'message': error_message}
        return jsonify({"status": "error", "message": error_message}), 500

    finally:
        cursor.close()
        conn.close()

# -----------------------------
# ATTENDANCE.
# -----------------------------
@app.route("/attendance")
def attendance():
    if "user" not in session:
        return redirect(url_for("login"))
        
    conn = obtener_conexion()
    attendance_records = []
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                a.attendance_id, 
                u.full_name, 
                a.check_in, 
                a.check_out
            FROM attendance a
            JOIN users u ON a.user_id = u.user_id
            ORDER BY a.check_in ASC
            FETCH FIRST 50 ROWS ONLY
        """)
        
        for row in cursor.fetchall():
            (record_id, name, check_in, check_out) = row
            attendance_records.append({
                'id': record_id,
                'name': name,
                'date': check_in.strftime("%Y-%m-%d"),
                'entry': check_in.strftime("%H:%M:%S"),
                'exit': check_out.strftime("%H:%M:%S") if check_out else '--'
            })
            
    except Exception as e:
        flash(f"Error fetching attendance records: {e}", "danger")
        
    finally:
        if conn:
            cursor.close()
            conn.close()

    return render_template("attendance.html", attendance=attendance_records)

# -----------------------------
# API - ATTENDANCE DATA.
# -----------------------------
@app.route("/api/attendance_data", methods=["GET"])
def attendance_data_api():
    if "user" not in session:
        pass
        
    conn = obtener_conexion()
    attendance_records = []
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                a.attendance_id, 
                u.full_name, 
                a.check_in, 
                a.check_out
            FROM attendance a
            JOIN users u ON a.user_id = u.user_id
            ORDER BY a.check_in ASC, a.attendance_id ASC
            FETCH FIRST 50 ROWS ONLY
        """)
        
        for row in cursor.fetchall():
            (record_id, name, check_in, check_out) = row
            attendance_records.append({
                'id': record_id,
                'name': name,
                'date': check_in.strftime("%Y-%m-%d"),
                'entry': check_in.strftime("%H:%M:%S"),
                'exit': check_out.strftime("%H:%M:%S") if check_out else '--'
            })
            
        rfid_message = session.pop('rfid_message', None)
        
        return jsonify({
            "attendance": attendance_records,
            "rfid_message": rfid_message
        })
        
    except Exception as e:
        return jsonify({"error": f"Error fetching attendance records: {e}"}), 500
        
    finally:
        if conn:
            cursor.close()
            conn.close()

# -----------------------------
# DELETE ATTENDANCE RECORD.
# -----------------------------
@app.route("/delete_attendance/<int:record_id>", methods=["POST"])
def delete_attendance(record_id):
    if session.get("role") != "owner":
        flash("Access denied. Only Owners can delete attendance records.", "danger")
        return redirect(get_user_dashboard())
        
    conn = obtener_conexion()
    
    try:
        cursor = conn.cursor()
        
        cursor.execute("""
            DELETE FROM attendance
            WHERE attendance_id = :record_id
        """, {"record_id": record_id})
        
        if cursor.rowcount == 0:
            flash(f"Error: Attendance record ID {record_id} not found.", "danger")
        else:
            conn.commit()
            flash(f"Attendance record ID {record_id} successfully deleted.", "success")

    except Exception as e:
        conn.rollback()
        flash(f"Database error during deletion: {e}", "danger")

    finally:
        if conn:
            cursor.close()
            conn.close()

    return redirect(url_for("attendance"))

# -------------------------------
# GENERATE ATTENDANCE REPORT CSV.
# -------------------------------
@app.route("/generate_attendance_report_csv", methods=["GET"])
def generate_attendance_report_csv():
    if session.get("role") != "owner":
        flash("Access denied. Only Owners can generate reports.", "danger")
        return redirect(get_user_dashboard())

    conn = obtener_conexion()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT 
                u.full_name, 
                a.check_in, 
                a.check_out,
                a.attendance_id
            FROM attendance a
            JOIN users u ON a.user_id = u.user_id
            ORDER BY a.check_in ASC
            FETCH FIRST 1000 ROWS ONLY
        """)
        attendance_data = cursor.fetchall()
        
        output = io.StringIO()
        
        output.write('\ufeff')
        
        writer = csv.writer(output)

        writer.writerow(['Record ID', 'Employee Name', 'Check-In Time', 'Check-Out Time', 'Duration (Hours)'])
        
        for row in attendance_data:
            record_id = row[3]
            name = row[0]
            check_in = row[1]
            check_out = row[2]
            
            check_in_str = check_in.strftime("%Y-%m-%d %H:%M:%S")
            
            duration_hours = ""
            check_out_str = "N/A"
            
            if check_out:
                duration = check_out - check_in
                duration_hours = f"{(duration.total_seconds() / 3600):.2f}"
                check_out_str = check_out.strftime("%Y-%m-%d %H:%M:%S")

            writer.writerow([record_id, name, check_in_str, check_out_str, duration_hours])

        csv_output_bytes = output.getvalue().encode('utf-8')
        
        response = make_response(csv_output_bytes)
        
        response.headers["Content-Disposition"] = "attachment; filename=Attendance_report_" + datetime.now().strftime("%Y%m%d") + ".csv"
        response.headers["Content-type"] = "text/csv; charset=utf-8"
        
        return response

    except Exception as e:
        flash(f"Error generating attendance report: {e}", "danger")
        return redirect(url_for('attendance'))
        
    finally:
        cursor.close()
        conn.close()

# -----------------------------
# SALES.
# -----------------------------
@app.route("/sales")
def sales():
    if "user" not in session:
        return redirect(url_for("login"))

    cart = session.get('cart', {})
    cart_items = []
    subtotal = 0
    for pid, item in cart.items():
        item_subtotal = item['price'] * item['quantity']
        subtotal += item_subtotal
        cart_items.append({
            'id': pid,
            'name': item['name'],
            'quantity': item['quantity'],
            'price': item['price'],
            'subtotal': item_subtotal
        })
    tax = subtotal * 0.15
    total = subtotal + tax

    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("SELECT product_id, name, price, stock_quantity FROM products ORDER BY product_id")
    products = [{'id': row[0], 'name': row[1], 'price': float(row[2]), 'stock': row[3]} for row in cursor.fetchall()]
    cursor.close()
    conn.close()

    return render_template(
        "sales.html",
        products=products,
        cart_items=cart_items,
        cart_subtotal=subtotal,
        cart_tax=tax,
        cart_total=total
    )

# -----------------------------
# PROCESS SALE.
# -----------------------------
@app.route('/process_sale', methods=['POST'])
def process_sale():
    if "user" not in session:
        return redirect(url_for("login"))

    cart = session.get('cart', {})
    if not cart:
        flash("The cart is empty.", "danger")
        return redirect(url_for('sales'))

    conn = obtener_conexion()
    cursor = conn.cursor()

    stock_errors = []
    validated_items_data = {}

    try:
        product_ids = [int(pid) for pid in cart.keys()]
        placeholders = ','.join([f':{i+1}' for i in range(len(product_ids))])
        
        cursor.execute(f"SELECT product_id, stock_quantity, price, name FROM products WHERE product_id IN ({placeholders})",
                             product_ids)
        
        db_products = {row[0]: {'stock': row[1], 'price': row[2], 'name': row[3]} for row in cursor.fetchall()}

        for product_id_str, item in cart.items():
            product_id = int(product_id_str)
            quantity_requested = int(item['quantity'])
            
            if product_id not in db_products:
                stock_errors.append(f"Product ID {product_id} not found.")
                continue

            stock_available = db_products[product_id]['stock']
            product_name = db_products[product_id]['name']
            product_price = db_products[product_id]['price']

            if stock_available < quantity_requested:
                stock_errors.append(f"Not enough stock for {product_name}. Available: {stock_available}")
            else:
                validated_items_data[product_id] = {
                    'quantity': quantity_requested,
                    'price': product_price
                }

        if stock_errors:
            for error in stock_errors:
                flash(f"Sale Failed: {error}", "danger")
            return redirect(url_for('sales'))

        total_sale = sum(item['price'] * item['quantity'] for item in validated_items_data.values())
        
        sale_id_var = cursor.var(int)
        cursor.execute("""
            INSERT INTO sales (user_id, total_amount, sale_date)
            VALUES ((SELECT user_id FROM users WHERE username = :username), :total_amount, :sale_date)
            RETURNING sale_id INTO :sale_id
        """, {
            "username": session['user'],
            "total_amount": total_sale,
            "sale_date": datetime.now(),
            "sale_id": sale_id_var
        })

        sale_id = sale_id_var.getvalue()[0]

        for product_id, data in validated_items_data.items():
            quantity = data['quantity']
            price = data['price']

            cursor.execute("""
                INSERT INTO sale_items (sale_id, product_id, quantity, price)
                VALUES (:sale_id, :product_id, :quantity, :price)
            """, {"sale_id": sale_id, "product_id": product_id, "quantity": quantity, "price": price})

            cursor.execute("UPDATE products SET stock_quantity = stock_quantity - :quantity WHERE product_id = :product_id",
                             {"quantity": quantity, "product_id": product_id})

        conn.commit()
        session['cart'] = {}
        flash("Sale processed successfully! Stock updated.", "success")

    except Exception as e:
        conn.rollback()
        flash(f"Error processing sale: Database transaction failed. Please try again. Detail: {e}", "danger")

    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('sales'))

# -----------------------------
# ADD TO CART.
# -----------------------------
@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    if "user" not in session:
        return redirect(url_for("login"))
        
    if 'cart' not in session:
        session['cart'] = {}

    product_id = request.form.get('product_id')
    quantity_to_add = int(request.form.get('quantity', 1))

    if not product_id:
        flash("No product selected.", "danger")
        return redirect(url_for('sales'))

    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("SELECT name, price, stock_quantity FROM products WHERE product_id = :id", {"id": product_id})
    product_data = cursor.fetchone()
    cursor.close()
    conn.close()

    if not product_data:
        flash("Product not found.", "danger")
        return redirect(url_for('sales'))

    product_name, product_price, stock_available = product_data[0], float(product_data[1]), product_data[2]

    cart = session['cart']
    current_cart_quantity = cart.get(product_id, {}).get('quantity', 0)
    
    new_total_quantity = current_cart_quantity + quantity_to_add

    if new_total_quantity > stock_available:
        flash(f"Sale Failed: Cannot add {quantity_to_add} unit(s) of {product_name}. The total requested quantity ({new_total_quantity}) exceeds the available stock ({stock_available}).", "danger")
        return redirect(url_for('sales'))

    if product_id in cart:
        cart[product_id]['quantity'] = new_total_quantity
    else:
        cart[product_id] = {
            'name': product_name,
            'price': product_price,
            'quantity': quantity_to_add,
            'stock': stock_available
        }

    session['cart'] = cart
    flash(f"Added {quantity_to_add} unit(s) of {product_name} to cart. Total: {new_total_quantity}.", "success")
    return redirect(url_for('sales'))

# -----------------------------
# REMOVE FROM CART.
# -----------------------------
@app.route('/remove_from_cart', methods=['POST'])
def remove_from_cart():
    if "user" not in session:
        return redirect(url_for("login"))

    product_id = request.form.get('product_id')
    cart = session.get('cart', {})

    if product_id in cart:
        del cart[product_id]
        session['cart'] = cart
        flash("Product removed from cart.", "info")
    return redirect(url_for('sales'))

# -----------------------------
# INVENTORY.
# -----------------------------
@app.route("/inventory")
def inventory():
    if session.get("role") != "owner":
        return redirect(get_user_dashboard())

    conn = obtener_conexion()
    if conn is None:
        flash("Error connecting to database.", "danger")
        return redirect(url_for("owner_dashboard"))

    cursor = conn.cursor()
    cursor.execute("""
        SELECT material_id, name, description, stock_quantity, unit, min_stock
        FROM materials
        ORDER BY material_id
    """)
    materials = cursor.fetchall()
    cursor.close()
    conn.close()

    dht_data = {"temperature": 23.5, "humidity": 60, "status": "Normal"}

    return render_template("inventory.html", materials=materials, dht=dht_data)

# -----------------------------
# PRODUCTION.
# -----------------------------
@app.route('/production', methods=['GET'])
def production():
    if session.get("user") is None:
        return redirect(url_for("login"))
    
    if session.get("role") not in ["owner", "employee"]:
        return redirect(get_user_dashboard())
        
    conn = obtener_conexion()
    cursor = conn.cursor()
    products = []
    production_history = []
    
    try:
        cursor.execute("SELECT product_id, name, stock_quantity FROM products ORDER BY name")
        products = [{'id': row[0], 'name': row[1], 'stock': row[2]} for row in cursor.fetchall()]
        
        cursor.execute("""
            SELECT 
                p.production_id, 
                prod.name, 
                p.quantity_produced, 
                p.production_date
            FROM production p
            JOIN products prod ON p.product_id = prod.product_id
            WHERE p.status = 'completed'
            ORDER BY p.production_date DESC
        """)
        
        for row in cursor.fetchall():
            (prod_id, name, quantity, date_start) = row
            production_history.append({
                'id': prod_id,
                'name': name,
                'quantity': quantity,
                'date': date_start.strftime("%Y-%m-%d %H:%M:%S")
            })

    except Exception as e:
        flash(f"Error fetching production data: {e}", "danger")
        return redirect(get_user_dashboard())
        
    finally:
        cursor.close()
        conn.close()

    return render_template("production.html", products=products, production_history=production_history)

# -----------------------------
# REGISTER FINISHED LOT.
# -----------------------------
@app.route('/register_finished_lot', methods=['POST'])
def register_finished_lot():
    if session.get("user") is None:
        return redirect(url_for("login"))
    
    if session.get("role") not in ["owner", "employee"]:
        flash("Access denied.", "danger")
        return redirect(get_user_dashboard())
        
    product_id = request.form.get('product_id')
    quantity = request.form.get('quantity')
    
    if not all([product_id, quantity]):
        flash("Product and quantity are required.", "danger")
        return redirect(url_for('production'))

    product_id = int(product_id)
    quantity = int(quantity)

    conn = obtener_conexion()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            UPDATE products
            SET stock_quantity = stock_quantity + :quantity
            WHERE product_id = :product_id
        """, {"quantity": quantity, "product_id": product_id})

        cursor.execute("""
            INSERT INTO production (product_id, quantity_produced, status)
            VALUES (:product_id, :quantity, 'completed')
        """, {
            "product_id": product_id,
            "quantity": quantity
        })

        conn.commit()
        flash(f"Production lot for {quantity} units registered. Stock updated successfully!", "success")

    except Exception as e:
        conn.rollback()
        flash(f"Database error during production registration: {e}", "danger")

    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('production'))

# -----------------------------
# MONITORING
# -----------------------------
@app.route("/monitoring")
def monitoring():
    if session.get("role") != "owner":
        return redirect(get_user_dashboard())
        
    conn = obtener_conexion()
    dht_data = None
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT temperature, humidity, status, recorded_at
            FROM monitoring
            ORDER BY recorded_at DESC
            FETCH FIRST 1 ROW ONLY
        """)
        last_record = cursor.fetchone()
        
        if last_record:
            (temp, hum, status, recorded_at) = last_record
            dht_data = {
                "temperature": float(temp),
                "humidity": float(hum),
                "status": status,
                "recorded_at": recorded_at.strftime("%Y-%m-%d %H:%M:%S")
            }
        
    except Exception as e:
        print(f"Error fetching monitoring data: {e}")
        flash("Error fetching monitoring data.", "danger")

    finally:
        if conn:
            cursor.close()
            conn.close()

    if dht_data is None:
        dht_data = {
            "temperature": 0.0,
            "humidity": 0.0,
            "status": "No Data",
            "recorded_at": "N/A"
        }
        
    return render_template("monitoring.html", dht=dht_data)

# -----------------------------
# API - DHT DATA.
# -----------------------------
@app.route("/api/dht_data", methods=["POST"])
def dht_data_api():
    data = request.get_json()
    temperature = data.get("temperature")
    humidity = data.get("humidity")
    
    if temperature is None or humidity is None:
        return jsonify({"status": "error", "message": "Temperature or humidity data missing"}), 400

    if temperature > 30 or humidity > 70:
        status = "High Warning"
        create_alert(f"HIGH TEMP/HUM: Temp: {temperature}°C, Humidity: {humidity}%", 'warning')
    elif temperature < 18 or humidity < 40:
        status = "Low Warning"
    else:
        status = "Normal"

    conn = obtener_conexion()
    if conn is None:
        return jsonify({"status": "error", "message": "Database connection error"}), 500

    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO monitoring (temperature, humidity, status)
            VALUES (:temp, :hum, :status)
        """, {"temp": temperature, "hum": humidity, "status": status})
        
        conn.commit()
        return jsonify({"status": "success", "message": "DHT data recorded", "temp": temperature, "hum": humidity}), 200

    except Exception as e:
        conn.rollback()
        error_message = f"Database error inserting DHT data: {e}"
        print(error_message)
        return jsonify({"status": "error", "message": error_message}), 500

    finally:
        cursor.close()
        conn.close()

# -----------------------------
# ALERTS.
# -----------------------------
@app.route("/alerts")
def alerts():
    if session.get("role") != "owner":
        return redirect(get_user_dashboard())
        
    if "user" not in session:
        return redirect(url_for("login"))

    conn = obtener_conexion()
    alerts_active = []
    alerts_resolved = []
    
    try:
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT alert_id, message, alert_type, created_at
            FROM alerts
            WHERE resolved = 0
            ORDER BY created_at DESC
        """)
        
        for row in cursor.fetchall():
            alerts_active.append({
                'id': row[0],
                'message': row[1],
                'type': row[2],
                'date': row[3].strftime("%Y-%m-%d %H:%M")
            })

        cursor.execute("""
            SELECT alert_id, message, alert_type, created_at
            FROM alerts
            WHERE resolved = 1
            ORDER BY created_at DESC
            FETCH FIRST 50 ROWS ONLY
        """)
        
        for row in cursor.fetchall():
            alerts_resolved.append({
                'id': row[0],
                'message': row[1],
                'type': row[2],
                'date': row[3].strftime("%Y-%m-%d %H:%M")
            })
            
        cursor.close()

    except Exception as e:
        flash(f"Error fetching alerts: {e}", "danger")

    finally:
        if conn:
            conn.close()

    return render_template("alerts.html", 
                           alerts_active=alerts_active, 
                           alerts_resolved=alerts_resolved)

# -----------------------------
# RESOLVE ALERT.
# -----------------------------
@app.route("/resolve_alert/<int:alert_id>", methods=["POST"])
def resolve_alert(alert_id):
    if session.get("role") != "owner":
        flash("Access denied.", "danger")
        return redirect(get_user_dashboard())
        
    if "user" not in session:
        return redirect(url_for("login"))

    conn = obtener_conexion()
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE alerts
            SET resolved = 1
            WHERE alert_id = :alert_id
        """, {"alert_id": alert_id})

        conn.commit()
        flash(f"Alert ID {alert_id} marked as resolved.", "success")

    except Exception as e:
        conn.rollback()
        flash(f"Database error resolving alert: {e}", "danger")

    finally:
        if conn:
            cursor.close()
            conn.close()

    return redirect(url_for("alerts"))

def create_alert(message, alert_type):
    conn = obtener_conexion()
    if conn is None:
        print("ERROR: Could not connect to DB to create alert.")
        return False
    
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO alerts (message, alert_type, created_at, resolved)
            VALUES (:message, :alert_type, CURRENT_TIMESTAMP, 0)
        """, {"message": message, "alert_type": alert_type})
        
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error inserting alert: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

# -----------------------------
# NOTICES.
# -----------------------------
@app.route("/notices")
def notices():
    if "user" not in session:
        return redirect(url_for("login"))

    conn = obtener_conexion()
    notices_list = []
    
    can_add_notice = session.get("role") == "owner"

    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT notice_id, title, content, created_at
            FROM notices
            ORDER BY created_at DESC
        """)
        
        for row in cursor.fetchall():
            notices_list.append({
                'id': row[0],
                'title': row[1],
                'content': row[2],
                'date': row[3].strftime("%Y-%m-%d %H:%M")
            })
            
        cursor.close()

    except Exception as e:
        flash(f"Error fetching notices: {e}", "danger")

    finally:
        if conn:
            conn.close()

    return render_template("notices.html", notices=notices_list, can_add=can_add_notice)

# -----------------------------
# ADD NOTICE.
# -----------------------------
@app.route("/add_notice", methods=["POST"])
def add_notice():
    if session.get("role") != "owner":
        flash("Access denied. Only Owners can post notices.", "danger")
        return redirect(get_user_dashboard())
        
    title = request.form.get("title")
    content = request.form.get("content")
    
    if not title or not content:
        flash("Title and content are required.", "danger")
        return redirect(url_for("notices"))

    conn = obtener_conexion()
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO notices (title, content)
            VALUES (:title, :content)
        """, {"title": title, "content": content})

        conn.commit()
        flash("Notice published successfully!", "success")

    except Exception as e:
        conn.rollback()
        flash(f"Database error while publishing notice: {e}", "danger")

    finally:
        if conn:
            cursor.close()
            conn.close()

    return redirect(url_for("notices"))

# -----------------------------
# TICKETS.
# -----------------------------
@app.route("/tickets")
def tickets():
    if "user" not in session:
        return redirect(url_for("login"))
    
    if session.get("role") not in ["owner", "employee"]:
        return redirect(get_user_dashboard())

    conn = obtener_conexion()
    if conn is None:
        flash("Database connection error", "danger")
        return redirect(get_user_dashboard())

    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT s.sale_id, s.sale_date, u.username, s.total_amount
            FROM sales s
            JOIN users u ON s.user_id = u.user_id
            ORDER BY s.sale_date DESC
        """)
        sales_data = cursor.fetchall()

        tickets_list = []

        for sale in sales_data:
            sale_id, sale_date, username, total_amount = sale

            cursor.execute("""
                SELECT si.quantity, si.price, p.name
                FROM sale_items si
                JOIN products p ON si.product_id = p.product_id
                WHERE si.sale_id = :sale_id
            """, {"sale_id": sale_id})

            items_data = cursor.fetchall()

            items_list = []
            subtotal = 0
            for item in items_data:
                quantity, price, name = item
                item_subtotal = quantity * float(price)
                subtotal += item_subtotal
                items_list.append({
                    "name": name,
                    "quantity": quantity,
                    "price": float(price),
                    "subtotal": item_subtotal
                })

            tax = subtotal * 0.15
            total = subtotal + tax

            tickets_list.append({
                "sale_id": sale_id,
                "sale_date": sale_date.strftime("%Y-%m-%d %H:%M"),
                "username": username,
                "products": items_list,
                "subtotal": subtotal,
                "tax": tax,
                "total": total
            })

    except Exception as e:
        flash(f"Error fetching tickets: {e}", "danger")
        tickets_list = []

    finally:
        cursor.close()
        conn.close()

    return render_template("tickets.html", tickets=tickets_list)

# -----------------------------
# TICKET PDF.
# -----------------------------
@app.route("/ticket_pdf/<int:sale_id>")
def ticket_pdf(sale_id):
    if "user" not in session:
        return redirect(url_for("login"))
        
    conn = obtener_conexion()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT s.sale_id, s.sale_date, u.username, s.total_amount
        FROM sales s
        JOIN users u ON s.user_id = u.user_id
        WHERE s.sale_id = :sale_id
    """, {"sale_id": sale_id})
    sale = cursor.fetchone()

    if not sale:
        return "Ticket not found", 404

    sale_id, sale_date, username, total_amount = sale

    cursor.execute("""
        SELECT si.quantity, si.price, p.name
        FROM sale_items si
        JOIN products p ON si.product_id = p.product_id
        WHERE si.sale_id = :sale_id
    """, {"sale_id": sale_id})
    items = cursor.fetchall()
    cursor.close()
    conn.close()

    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=(80*mm, 250*mm))
    width, height = 80*mm, 250*mm
    y = height - 20*mm

    logo_path = os.path.join("static", "imagenes", "logo.png")
    processed_logo = os.path.join("static", "imagenes", "logo_whitebg.jpg")

    if os.path.exists(logo_path):
        img = Image.open(logo_path).convert("RGBA")
        white_bg = Image.new("RGB", img.size, (255, 255, 255))
        white_bg.paste(img, mask=img.split()[3])
        white_bg.save(processed_logo, "JPEG", quality=95)

        c.drawImage(processed_logo, 15*mm, y-20*mm,
                     width=50*mm, height=15*mm,
                     preserveAspectRatio=True)

    y -= 25*mm

    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(width/2, y, "LOS PELUCHES")
    y -= 7*mm
    c.setFont("Helvetica-BoldOblique", 9)
    c.drawCentredString(width/2, y, "Sales Ticket")
    y -= 10*mm

    c.setFont("Helvetica", 8)
    c.drawString(5*mm, y, f"Ticket #: {sale_id}")
    y -= 5*mm
    c.drawString(5*mm, y, f"Date: {sale_date}")
    y -= 5*mm
    c.drawString(5*mm, y, f"Customer: {username}")
    y -= 8*mm

    c.setFont("Helvetica-Bold", 8)
    c.setStrokeColor(colors.black)
    c.line(2*mm, y, width-2*mm, y)
    y -= 5*mm
    c.drawString(5*mm, y, "Product")
    c.drawString(35*mm, y, "Qty")
    c.drawString(45*mm, y, "Price")
    c.drawString(60*mm, y, "Subtotal")
    y -= 3*mm
    c.line(2*mm, y, width-2*mm, y)
    y -= 5*mm

    c.setFont("Helvetica", 8)
    subtotal = 0
    for item in items:
        quantity, price, name = item
        item_subtotal = quantity * float(price)
        subtotal += item_subtotal

        if len(name) > 15:
            name = name[:12] + "..."

        c.drawString(5*mm, y, name)
        c.drawRightString(42*mm, y, str(quantity))
        c.drawRightString(57*mm, y, f"${price:.2f}")
        c.drawRightString(75*mm, y, f"${item_subtotal:.2f}")
        y -= 5*mm

    y -= 2*mm
    c.line(2*mm, y, width-2*mm, y)
    y -= 5*mm
    tax = subtotal * 0.15
    total = subtotal + tax

    c.drawRightString(75*mm, y, f"Subtotal: ${subtotal:.2f}")
    y -= 5*mm
    c.drawRightString(75*mm, y, f"Tax (15%): ${tax:.2f}")
    y -= 5*mm
    c.setFont("Helvetica-Bold", 10)
    c.drawRightString(75*mm, y, f"TOTAL: ${total:.2f}")
    y -= 10*mm
    c.line(2*mm, y, width-2*mm, y)
    y -= 5*mm

    c.setFont("Helvetica-Oblique", 7)
    c.drawCentredString(width/2, y, "Thank you for your purchase!")
    y -= 3*mm
    c.drawCentredString(width/2, y, "Visit again!")

    c.setLineWidth(0.5)
    c.rect(1*mm, 1*mm, width-2*mm, height-2*mm)

    c.showPage()
    c.save()

    buffer.seek(0)
    return send_file(buffer, as_attachment=True,
                     download_name=f"ticket_{sale_id}.pdf",
                     mimetype='application/pdf')

# -----------------------------
# STATISTICS.
# -----------------------------
@app.route("/statistics")
def statistics():
    if session.get("role") != "owner":
        return redirect(get_user_dashboard())
        
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("statistics.html")

# -----------------------------
# API - CONSOLIDATED STATISTICS (DATA FOR CHARTS).
# -----------------------------
@app.route("/api/get_stats_data", methods=["GET"])
def get_stats_data():
    if session.get("role") != "owner":
        return jsonify({"error": "Access denied"}), 403

    conn = obtener_conexion()
    cursor = conn.cursor()
    
    stats = {
        'monthly_sales': [
            {'month': 'Sep', 'revenue': 0, 'orders': 0},
            {'month': 'Oct', 'revenue': 3800, 'orders': 120},
            {'month': 'Nov', 'revenue': 5100, 'orders': 180},
            {'month': 'Dec', 'revenue': 6000, 'orders': 210},
        ],
        'product_volumes': [],
        'material_stock_levels': []
    }

    try:
        cursor.execute("""
            SELECT 
                p.name, 
                SUM(si.quantity) AS total_sold
            FROM sale_items si
            JOIN products p ON si.product_id = p.product_id
            GROUP BY p.name
            ORDER BY total_sold DESC
            FETCH FIRST 5 ROWS ONLY
        """)
        product_volumes_db = cursor.fetchall()
        if product_volumes_db:
             stats['product_volumes'] = [{'name': row[0], 'sold': int(row[1])} for row in product_volumes_db]


        LOW_STOCK_THRESHOLD = 5
        cursor.execute("""
            SELECT 
                name, 
                stock_quantity, 
                min_stock
            FROM materials
            WHERE min_stock > 0 OR stock_quantity < :threshold
            FETCH FIRST 5 ROWS ONLY
        """, {"threshold": LOW_STOCK_THRESHOLD})
        material_stock_db = cursor.fetchall()
        if material_stock_db:
            stats['material_stock_levels'] = [{'name': row[0], 'stock': row[1], 'min': row[2]} for row in material_stock_db]

        return jsonify(stats)

    except Exception as e:
        print(f"DATABASE ERROR during statistics query: {e}")
        return jsonify(stats)
    finally:
        cursor.close()
        conn.close()

# -----------------------------
# REPORTS.
# -----------------------------
@app.route("/reports")
def reports():
    if session.get("role") != "owner":
        flash("Access denied. Only Owners can view reports.", "danger")
        return redirect(get_user_dashboard())
        
    return render_template("reports.html")

# -----------------------------
# GENERATE SALES REPORT.
# -----------------------------
@app.route("/generate_sales_report", methods=["GET"])
def generate_sales_report():
    if session.get("role") != "owner":
        flash("Access denied.", "danger")
        return redirect(get_user_dashboard())

    conn = obtener_conexion()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT 
                s.sale_id, 
                s.sale_date, 
                u.full_name, 
                s.total_amount
            FROM sales s
            JOIN users u ON s.user_id = u.user_id
            ORDER BY s.sale_id DESC
        """)
        sales_headers = cursor.fetchall()
        
        output = io.StringIO()
        output.write('\ufeff')
        writer = csv.writer(output)

        writer.writerow([
            'Sale ID', 
            'Date', 
            'Employee', 
            'Total Sale Amount', 
            'Product Name', 
            'Quantity Sold', 
            'Unit Price', 
            'Item Subtotal'
        ])
        
        for sale in sales_headers:
            sale_id, sale_date, employee_name, total_amount = sale
            
            date_str = sale_date.strftime("%Y-%m-%d %H:%M:%S")

            cursor.execute("""
                SELECT 
                    p.name, 
                    si.quantity, 
                    si.price,
                    (si.quantity * si.price) AS item_subtotal
                FROM sale_items si
                JOIN products p ON si.product_id = p.product_id
                WHERE si.sale_id = :sale_id
            """, {"sale_id": sale_id})
            
            sale_items = cursor.fetchall()
            
            is_first_item = True
            for item in sale_items:
                product_name, quantity, price, item_subtotal = item
                
                if is_first_item:
                    writer.writerow([
                        sale_id,
                        date_str,
                        employee_name,
                        f"${total_amount:.2f}",
                        product_name,
                        quantity,
                        f"${price:.2f}",
                        f"${item_subtotal:.2f}"
                    ])
                    is_first_item = False
                else:
                    writer.writerow([
                        sale_id,
                        '',
                        '',
                        '',
                        product_name,
                        quantity,
                        f"${price:.2f}",
                        f"${item_subtotal:.2f}"
                    ])


        csv_output_bytes = output.getvalue().encode('utf-8')
        response = make_response(csv_output_bytes)
        
        response.headers["Content-Disposition"] = "attachment; filename=Sales_Detail_Report_" + datetime.now().strftime("%Y%m%d") + ".csv"
        response.headers["Content-type"] = "text/csv; charset=utf-8"
        
        return response

    except Exception as e:
        flash(f"Error generating sales report: {e}", "danger")
        return redirect(url_for('reports'))
        
    finally:
        cursor.close()
        conn.close()

# -----------------------------
# GENERATE LOW STOCK INVENTORY REPORT (CSV).
# -----------------------------
@app.route("/generate_low_stock_report_csv", methods=["GET"])
def generate_low_stock_report_csv():
    if session.get("role") != "owner":
        flash("Access denied. Only Owners can generate reports.", "danger")
        return redirect(get_user_dashboard())

    conn = obtener_conexion()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT 
                name, 
                stock_quantity, 
                min_stock,
                unit,
                'Material' as item_type
            FROM materials
            WHERE stock_quantity < min_stock
            ORDER BY stock_quantity ASC
        """)
        low_materials = cursor.fetchall()
        
        LOW_STOCK_PLUSHIE_THRESHOLD = 10
        cursor.execute("""
            SELECT 
                name, 
                stock_quantity, 
                :threshold as min_stock,
                'Units' as unit,
                'Product' as item_type
            FROM products
            WHERE stock_quantity < :threshold
            ORDER BY stock_quantity ASC
        """, {"threshold": LOW_STOCK_PLUSHIE_THRESHOLD})
        low_products = cursor.fetchall()
        
        all_low_stock = low_materials + low_products
        
        output = io.StringIO()
        output.write('\ufeff')
        writer = csv.writer(output)

        writer.writerow([
            'Item Type', 
            'Name', 
            'Current Stock', 
            'Min Required Stock', 
            'Unit/Measure', 
            'Status'
        ])
        
        for item in all_low_stock:
            name, current_stock, min_stock, unit, item_type = item
            
            difference = min_stock - current_stock
            status = f"CRITICAL: Missing {difference} {unit}"
            
            writer.writerow([
                item_type,
                name,
                current_stock,
                min_stock,
                unit,
                status
            ])

        csv_output_bytes = output.getvalue().encode('utf-8')
        response = make_response(csv_output_bytes)
        
        response.headers["Content-Disposition"] = "attachment; filename=Low_Stock_Report_" + datetime.now().strftime("%Y%m%d") + ".csv"
        response.headers["Content-type"] = "text/csv; charset=utf-8"
        
        return response

    except Exception as e:
        flash(f"Error generating low stock report: {e}", "danger")
        return redirect(url_for('reports'))
        
    finally:
        cursor.close()
        conn.close()

# -----------------------------
# GENERATE PRODUCTION VOLUME SUMMARY REPORT (CSV).
# -----------------------------
@app.route("/generate_production_summary_csv", methods=["GET"])
def generate_production_summary_csv():
    if session.get("role") != "owner":
        flash("Access denied. Only Owners can generate reports.", "danger")
        return redirect(get_user_dashboard())

    conn = obtener_conexion()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT 
                prod.name, 
                SUM(p.quantity_produced) AS total_produced,
                p.status
            FROM production p
            JOIN products prod ON p.product_id = prod.product_id
            WHERE p.production_date >= SYSDATE - 90
            GROUP BY prod.name, p.status
            ORDER BY prod.name, p.status
        """)
        raw_data = cursor.fetchall()

        production_summary = {}
        
        for name, quantity, status in raw_data:
            if name not in production_summary:
                production_summary[name] = {'COMPLETED': 0, 'PENDING': 0, 'TOTAL': 0}
            
            status_upper = status.strip().upper()
            if status_upper in ['COMPLETED', 'PENDING']:
                production_summary[name][status_upper] = quantity
                production_summary[name]['TOTAL'] += quantity

        output = io.StringIO()
        output.write('\ufeff')
        writer = csv.writer(output)

        writer.writerow([
            'Product Name', 
            'Total Produced (90 days)', 
            'Units Completed', 
            'Units Pending', 
            'Completion Rate (%)',
            'Time Period'
        ])
        
        for name, data in production_summary.items():
            total = data['TOTAL']
            completed = data['COMPLETED']
            pending = data['PENDING']
            
            completion_rate = (completed / total) * 100 if total > 0 else 0
            
            writer.writerow([
                name,
                total,
                completed,
                pending,
                f"{completion_rate:.2f}%",
                'Last 90 Days'
            ])

        csv_output_bytes = output.getvalue().encode('utf-8')
        response = make_response(csv_output_bytes)
        
        response.headers["Content-Disposition"] = "attachment; filename=Production_Summary_90D_" + datetime.now().strftime("%Y%m%d") + ".csv"
        response.headers["Content-type"] = "text/csv; charset=utf-8"
        
        return response

    except Exception as e:
        flash(f"Error generating production report: {e}", "danger")
        return redirect(url_for('reports'))
        
    finally:
        cursor.close()
        conn.close()

# -----------------------------
# GENERATE EMPLOYEE ATTENDANCE (MONTHLY) REPORT - DETAILED (CSV).
# -----------------------------
@app.route("/generate_employee_attendance_monthly_csv", methods=["GET"])
def generate_employee_attendance_monthly_csv():
    if session.get("role") != "owner":
        flash("Access denied. Only Owners can generate reports.", "danger")
        return redirect(get_user_dashboard())

    conn = obtener_conexion()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT 
                u.full_name,
                u.username,
                a.check_in,
                a.check_out,
                (EXTRACT(DAY FROM (a.check_out - a.check_in)) * 24) +
                EXTRACT(HOUR FROM (a.check_out - a.check_in)) +
                (EXTRACT(MINUTE FROM (a.check_out - a.check_in)) / 60) +
                (EXTRACT(SECOND FROM (a.check_out - a.check_in)) / 3600) AS daily_hours
            FROM attendance a
            JOIN users u ON a.user_id = u.user_id
            WHERE 
                a.check_out IS NOT NULL AND 
                a.check_in >= TRUNC(SYSDATE, 'MM') AND 
                a.check_in < ADD_MONTHS(TRUNC(SYSDATE, 'MM'), 1)
            ORDER BY u.full_name, a.check_in
        """)
        daily_details = cursor.fetchall()
        
        grouped_data = {}
        
        for name, username, check_in, check_out, daily_hours in daily_details:
            if name not in grouped_data:
                grouped_data[name] = {'username': username, 'total': 0.0, 'details': []}
            
            grouped_data[name]['total'] += daily_hours
            
            grouped_data[name]['details'].append({
                'date': check_in.strftime("%Y-%m-%d"),
                'check_in_time': check_in.strftime("%H:%M:%S"),
                'check_out_time': check_out.strftime("%H:%M:%S"),
                'daily_hours': daily_hours
            })

        output = io.StringIO()
        output.write('\ufeff')
        writer = csv.writer(output)

        month_year = datetime.now().strftime("%B %Y")
        writer.writerow([f'Employee Attendance Detail and Summary for {month_year}'])
        writer.writerow([])
        
        writer.writerow([
            'Full Name', 
            'Username', 
            'Date', 
            'Check-In Time', 
            'Check-Out Time', 
            'Daily Logged Hours',
            'Monthly Total (Summary)'
        ])
        
        for full_name in sorted(grouped_data.keys()):
            employee_data = grouped_data[full_name]
            username = employee_data['username']
            total_hours = employee_data['total']
            
            for i, detail in enumerate(employee_data['details']):
                monthly_total_display = f"{total_hours:.2f}" if i == len(employee_data['details']) - 1 else ''
                
                writer.writerow([
                    full_name,
                    username,
                    detail['date'],
                    detail['check_in_time'],
                    detail['check_out_time'],
                    f"{detail['daily_hours']:.2f}",
                    monthly_total_display
                ])

            writer.writerow(['-', '-', '-', '-', '-', '-', '-'])

        csv_output_bytes = output.getvalue().encode('utf-8')
        response = make_response(csv_output_bytes)
        
        response.headers["Content-Disposition"] = "attachment; filename=Monthly_Attendance_Detail_" + datetime.now().strftime("%Y%m") + ".csv"
        response.headers["Content-type"] = "text/csv; charset=utf-8"
        
        return response

    except Exception as e:
        flash(f"Error generating monthly attendance report: {e}", "danger")
        return redirect(url_for('reports'))
        
    finally:
        cursor.close()
        conn.close()

# -----------------------------
# MAIN
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)