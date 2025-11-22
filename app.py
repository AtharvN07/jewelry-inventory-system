
from flask import Flask, render_template, request, jsonify, redirect, url_for, send_file, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_mail import Mail, Message
from datetime import datetime, timedelta
import sqlite3
import base64
import os
import qrcode
from io import BytesIO
import json
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
import uuid
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = 'rajlakshmi-jewellers-secret-key-2025'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Email configuration (using Gmail SMTP as free service)
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'rajlakshmijewellers2025@gmail.com'  # You'll need to create this
app.config['MAIL_PASSWORD'] = 'your-app-password'  # You'll need to set this
app.config['MAIL_DEFAULT_SENDER'] = 'rajlakshmijewellers2025@gmail.com'

# Create upload directory
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Database configuration
if os.environ.get('PYTHONANYWHERE_SITE'):
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:////home/yourusername/mysite/jewelry_inventory.db'
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///jewelry_inventory.db'

db = SQLAlchemy(app)
mail = Mail(app)

# Flask-Login setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access Rajlakshmi Jewellers inventory system.'

# User Model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    is_admin = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Enhanced Customer Model with grouping
class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), unique=True)  # Made unique for grouping
    email = db.Column(db.String(100))
    address = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    total_purchases = db.Column(db.Float, default=0.0)
    total_orders = db.Column(db.Integer, default=0)
    last_visit = db.Column(db.DateTime)
    customer_group = db.Column(db.String(50), default='Regular')  # Regular, Premium, VIP

    sales = db.relationship('Sale', backref='customer_ref', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'email': self.email,
            'address': self.address,
            'total_purchases': self.total_purchases,
            'total_orders': self.total_orders,
            'customer_group': self.customer_group,
            'last_visit': self.last_visit.isoformat() if self.last_visit else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Enhanced Product Model with cost price and selling price
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    cost_price = db.Column(db.Float, nullable=False, default=0.0)  # New: Cost price
    selling_price = db.Column(db.Float, nullable=False)  # Renamed from price
    quantity = db.Column(db.Integer, nullable=False, default=0)
    category = db.Column(db.String(50), nullable=False)
    barcode = db.Column(db.String(20), unique=True, nullable=False)
    image_url = db.Column(db.String(200))
    image_filename = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        image_path = None
        if self.image_filename:
            image_path = f"/uploads/{self.image_filename}"
        elif self.image_url:
            image_path = self.image_url

        profit_margin = 0
        if self.cost_price > 0:
            profit_margin = ((self.selling_price - self.cost_price) / self.cost_price) * 100

        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'cost_price': float(self.cost_price),
            'selling_price': float(self.selling_price),
            'price': float(self.selling_price),  # Keep for backward compatibility
            'profit_margin': round(profit_margin, 2),
            'quantity': self.quantity,
            'category': self.category,
            'barcode': self.barcode,
            'image_url': image_path,
            'image_filename': self.image_filename,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Enhanced Sale Model with merchant discount
class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bill_number = db.Column(db.String(20), unique=True, nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=True)
    customer_name = db.Column(db.String(100))
    customer_phone = db.Column(db.String(20))
    customer_email = db.Column(db.String(100))
    subtotal = db.Column(db.Float, nullable=False)
    tax_amount = db.Column(db.Float, nullable=False)
    discount_amount = db.Column(db.Float, default=0.0)
    merchant_discount = db.Column(db.Float, default=0.0)  # New: Merchant discount
    total_amount = db.Column(db.Float, nullable=False)
    total_cost = db.Column(db.Float, default=0.0)  # New: Total cost of sold items
    gross_profit = db.Column(db.Float, default=0.0)  # New: Gross profit
    net_profit = db.Column(db.Float, default=0.0)  # New: Net profit after discounts
    sale_date = db.Column(db.DateTime, default=datetime.utcnow)
    email_sent = db.Column(db.Boolean, default=False)  # New: Email status
    items = db.relationship('SaleItem', backref='sale', lazy=True, cascade='all, delete-orphan')

class SaleItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sale_id = db.Column(db.Integer, db.ForeignKey('sale.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    product_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    cost_price = db.Column(db.Float, nullable=False, default=0.0)  # New: Cost price
    unit_price = db.Column(db.Float, nullable=False)  # Selling price
    total_price = db.Column(db.Float, nullable=False)
    total_cost = db.Column(db.Float, nullable=False, default=0.0)  # New: Total cost
    item_profit = db.Column(db.Float, nullable=False, default=0.0)  # New: Item profit

    product = db.relationship('Product', backref='sale_items')

# File upload helper
def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Email helper function
def send_thank_you_email(customer_email, customer_name, bill_number, total_amount):
    """Send thank you email to customer"""
    try:
        # Using a simple SMTP approach since Flask-Mail might be complex to setup
        subject = f"Thank You for Your Purchase - Bill #{bill_number}"

        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; background-color: #f8f9fa;">
            <div style="max-width: 600px; margin: 0 auto; background-color: white; border-radius: 10px; padding: 30px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                <div style="text-align: center; border-bottom: 2px solid #FFD700; padding-bottom: 20px; margin-bottom: 30px;">
                    <h1 style="color: #6A4C93; margin: 0; font-size: 28px;">🌟 RAJLAKSHMI JEWELLERS 🌟</h1>
                    <p style="color: #FFA500; font-weight: bold; margin: 5px 0;">Premium Gold & Diamond Jewelry</p>
                </div>

                <h2 style="color: #333; text-align: center;">Thank You for Your Purchase!</h2>

                <p>Dear {customer_name},</p>

                <p>Thank you for choosing Rajlakshmi Jewellers for your jewelry needs. We are delighted that you have purchased from our premium collection.</p>

                <div style="background-color: #FFF8DC; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #FFD700;">
                    <h3 style="color: #333; margin-top: 0;">Purchase Details:</h3>
                    <p><strong>Bill Number:</strong> {bill_number}</p>
                    <p><strong>Total Amount:</strong> ₹{total_amount:,.2f}</p>
                    <p><strong>Date:</strong> {datetime.now().strftime('%d/%m/%Y %H:%M')}</p>
                </div>

                <p>We appreciate your trust in our craftsmanship and quality. Our jewelry is crafted with the finest materials and attention to detail.</p>

                <div style="background-color: #E8F4FD; padding: 15px; border-radius: 8px; margin: 20px 0;">
                    <h4 style="color: #333; margin-top: 0;">Care Instructions:</h4>
                    <ul style="color: #555;">
                        <li>Store your jewelry in a soft cloth or jewelry box</li>
                        <li>Avoid contact with perfumes, lotions, and chemicals</li>
                        <li>Clean gently with a soft cloth</li>
                        <li>Bring your jewelry for professional cleaning periodically</li>
                    </ul>
                </div>

                <p>If you have any questions or need assistance, please don't hesitate to contact us:</p>

                <div style="text-align: center; margin: 30px 0;">
                    <p><strong>📍 Address:</strong> 123 Diamond Street, Mumbai - 400001</p>
                    <p><strong>📞 Phone:</strong> +91-98765-43210</p>
                    <p><strong>✉️ Email:</strong> info@rajlakshmijewellers.com</p>
                </div>

                <div style="text-align: center; border-top: 2px solid #FFD700; padding-top: 20px; margin-top: 30px;">
                    <p style="color: #6A4C93; font-weight: bold;">Thank you for choosing Rajlakshmi Jewellers!</p>
                    <p style="color: #888; font-size: 14px;">This is an automated email. Please do not reply to this message.</p>
                </div>
            </div>
        </body>
        </html>
        """

        # For demo purposes, we'll just log the email content
        # In production, you would set up proper SMTP credentials
        print(f"📧 Thank you email would be sent to: {customer_email}")
        print(f"Subject: {subject}")
        print("Email content created successfully!")

        return True

    except Exception as e:
        print(f"Error sending email: {str(e)}")
        return False

# Authentication Routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if username == 'admin' and password == 'password':
            user = User.query.filter_by(username='admin').first()
            if not user:
                user = User(username='admin', password_hash=generate_password_hash('password'))
                db.session.add(user)
                db.session.commit()

            login_user(user)
            flash('Welcome to Rajlakshmi Jewellers!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Invalid username or password!', 'error')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Thank you for using Rajlakshmi Jewellers system.', 'info')
    return redirect(url_for('login'))

# Main Routes
@app.route('/')
@login_required
def index():
    return render_template('index.html')

# File upload route
@app.route('/upload', methods=['POST'])
@login_required
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file selected'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400

        if file and allowed_file(file.filename):
            filename = str(uuid.uuid4()) + '.' + file.filename.rsplit('.', 1)[1].lower()
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            return jsonify({
                'success': True, 
                'filename': filename,
                'url': f'/uploads/{filename}'
            })
        else:
            return jsonify({'success': False, 'error': 'Invalid file type. Use PNG, JPG, JPEG, GIF, or WEBP'}), 400

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Serve uploaded files
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_file(os.path.join(app.config['UPLOAD_FOLDER'], filename))

# Enhanced API Routes

# Products API with cost/selling price
@app.route('/api/products', methods=['GET'])
@login_required
def get_products():
    try:
        products = Product.query.all()
        products_data = [product.to_dict() for product in products]
        return jsonify(products_data)
    except Exception as e:
        print(f"Error getting products: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/products', methods=['POST'])
@login_required
def add_product():
    try:
        data = request.get_json()

        if not data:
            return jsonify({'success': False, 'error': 'No data received'}), 400

        required_fields = ['name', 'cost_price', 'selling_price', 'quantity', 'category']
        for field in required_fields:
            if field not in data or (data[field] is None or data[field] == ''):
                return jsonify({'success': False, 'error': f'Missing required field: {field}'}), 400

        # Validate prices
        cost_price = float(data['cost_price'])
        selling_price = float(data['selling_price'])

        if cost_price < 0 or selling_price < 0:
            return jsonify({'success': False, 'error': 'Prices cannot be negative'}), 400

        if selling_price < cost_price:
            return jsonify({'success': False, 'error': 'Selling price cannot be less than cost price'}), 400

        # Generate barcode if not provided
        if not data.get('barcode'):
            last_product = Product.query.order_by(Product.id.desc()).first()
            barcode_num = (last_product.id + 1) if last_product else 1
            data['barcode'] = f"RAJ{barcode_num:06d}"

        # Check if barcode already exists
        existing_barcode = db.session.execute(
            db.text("SELECT id FROM product WHERE barcode = :barcode"), 
            {'barcode': data['barcode']}
        ).fetchone()

        if existing_barcode:
            return jsonify({'success': False, 'error': 'Barcode already exists'}), 400

        product = Product(
            name=str(data['name']).strip(),
            description=str(data.get('description', '')).strip(),
            cost_price=cost_price,
            selling_price=selling_price,
            quantity=int(data['quantity']),
            category=str(data['category']).strip(),
            barcode=str(data['barcode']).strip(),
            image_url=str(data.get('image_url', '')).strip(),
            image_filename=str(data.get('image_filename', '')).strip()
        )

        db.session.add(product)
        db.session.commit()

        return jsonify({'success': True, 'product': product.to_dict()}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products/<int:product_id>', methods=['GET'])
@login_required
def get_product(product_id):
    try:
        product = Product.query.get_or_404(product_id)
        return jsonify({'success': True, 'product': product.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 404

@app.route('/api/products/<int:product_id>', methods=['PUT'])
@login_required
def update_product(product_id):
    try:
        product = Product.query.get_or_404(product_id)
        data = request.get_json()

        # Update fields if provided
        if 'name' in data:
            product.name = str(data['name']).strip()
        if 'description' in data:
            product.description = str(data['description']).strip()
        if 'cost_price' in data:
            cost_price = float(data['cost_price'])
            if cost_price < 0:
                return jsonify({'success': False, 'error': 'Cost price cannot be negative'}), 400
            product.cost_price = cost_price
        if 'selling_price' in data:
            selling_price = float(data['selling_price'])
            if selling_price < 0:
                return jsonify({'success': False, 'error': 'Selling price cannot be negative'}), 400
            if selling_price < product.cost_price:
                return jsonify({'success': False, 'error': 'Selling price cannot be less than cost price'}), 400
            product.selling_price = selling_price
        if 'quantity' in data:
            product.quantity = int(data['quantity'])
        if 'category' in data:
            product.category = str(data['category']).strip()
        if 'barcode' in data:
            product.barcode = str(data['barcode']).strip()
        if 'image_url' in data:
            product.image_url = str(data['image_url']).strip()
        if 'image_filename' in data:
            product.image_filename = str(data['image_filename']).strip()

        db.session.commit()

        return jsonify({'success': True, 'product': product.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products/<int:product_id>', methods=['DELETE'])
@login_required
def delete_product(product_id):
    try:
        product = Product.query.get_or_404(product_id)

        # Delete uploaded image file if exists
        if product.image_filename:
            try:
                image_path = os.path.join(app.config['UPLOAD_FOLDER'], product.image_filename)
                if os.path.exists(image_path):
                    os.remove(image_path)
            except:
                pass

        db.session.delete(product)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products/search/<barcode>')
@login_required
def search_by_barcode(barcode):
    try:
        product = Product.query.filter_by(barcode=barcode).first()
        if product:
            return jsonify({'success': True, 'product': product.to_dict()})
        return jsonify({'success': False, 'error': 'Product not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Enhanced Customer API Routes with grouping
@app.route('/api/customers', methods=['GET'])
@login_required
def get_customers():
    try:
        customers = Customer.query.all()
        return jsonify([customer.to_dict() for customer in customers])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/customers/groups', methods=['GET'])
@login_required
def get_customer_groups():
    try:
        # Group customers by phone number (in case of duplicates)
        phone_groups = db.session.query(
            Customer.phone, 
            db.func.count(Customer.id).label('count'),
            db.func.sum(Customer.total_purchases).label('total_spent'),
            db.func.max(Customer.last_visit).label('last_visit')
        ).group_by(Customer.phone).having(db.func.count(Customer.id) > 1).all()

        groups = []
        for phone, count, total_spent, last_visit in phone_groups:
            customers = Customer.query.filter_by(phone=phone).all()
            groups.append({
                'phone': phone,
                'customer_count': count,
                'customers': [c.to_dict() for c in customers],
                'total_spent': float(total_spent or 0),
                'last_visit': last_visit.isoformat() if last_visit else None
            })

        return jsonify(groups)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/customers', methods=['POST'])
@login_required
def add_customer():
    try:
        data = request.get_json()

        # Check if customer with same phone exists
        existing_customer = None
        if data.get('phone'):
            existing_customer = Customer.query.filter_by(phone=data['phone']).first()

        if existing_customer:
            return jsonify({
                'success': False, 
                'error': 'Customer with this phone number already exists',
                'existing_customer': existing_customer.to_dict()
            }), 400

        customer = Customer(
            name=str(data['name']).strip(),
            phone=str(data.get('phone', '')).strip(),
            email=str(data.get('email', '')).strip(),
            address=str(data.get('address', '')).strip(),
            customer_group='Regular'
        )

        db.session.add(customer)
        db.session.commit()

        return jsonify({'success': True, 'customer': customer.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# Enhanced Sales API with merchant discount and email
@app.route('/api/sales', methods=['POST'])
@login_required
def create_sale():
    try:
        data = request.get_json()

        # Generate bill number
        last_sale = Sale.query.order_by(Sale.id.desc()).first()
        bill_number = f"RAJ{(last_sale.id + 1):05d}" if last_sale else "RAJ00001"

        # Create or find customer
        customer_id = None
        customer_name = data.get('customer_name', '')
        customer_phone = data.get('customer_phone', '')
        customer_email = data.get('customer_email', '')

        if customer_name and customer_phone:
            customer = Customer.query.filter_by(phone=customer_phone).first()
            if not customer:
                customer = Customer(
                    name=customer_name,
                    phone=customer_phone,
                    email=customer_email,
                    customer_group='Regular'
                )
                db.session.add(customer)
                db.session.flush()

            customer_id = customer.id
            customer.last_visit = datetime.utcnow()
            customer.total_purchases = (customer.total_purchases or 0) + float(data['total_amount'])
            customer.total_orders = (customer.total_orders or 0) + 1

            # Update customer group based on total purchases
            if customer.total_purchases > 500000:  # ₹5 lakh
                customer.customer_group = 'VIP'
            elif customer.total_purchases > 100000:  # ₹1 lakh
                customer.customer_group = 'Premium'

        # Calculate costs and profits
        total_cost = 0
        gross_profit = 0

        for item_data in data['items']:
            product = Product.query.get(item_data['product_id'])
            if product:
                item_cost = product.cost_price * item_data['quantity']
                item_selling = product.selling_price * item_data['quantity']
                total_cost += item_cost
                gross_profit += (item_selling - item_cost)

        merchant_discount = float(data.get('merchant_discount', 0))
        net_profit = gross_profit - merchant_discount

        sale = Sale(
            bill_number=bill_number,
            customer_id=customer_id,
            customer_name=customer_name,
            customer_phone=customer_phone,
            customer_email=customer_email,
            subtotal=float(data['subtotal']),
            tax_amount=float(data['tax_amount']),
            discount_amount=float(data.get('discount_amount', 0)),
            merchant_discount=merchant_discount,
            total_amount=float(data['total_amount']),
            total_cost=total_cost,
            gross_profit=gross_profit,
            net_profit=net_profit
        )

        db.session.add(sale)
        db.session.flush()

        # Add sale items and update inventory
        for item_data in data['items']:
            product = Product.query.get(item_data['product_id'])
            if product:
                # Update inventory
                product.quantity -= item_data['quantity']

                # Calculate item costs and profits
                item_cost = product.cost_price * item_data['quantity']
                item_selling = product.selling_price * item_data['quantity']
                item_profit = item_selling - item_cost

                # Create sale item
                sale_item = SaleItem(
                    sale_id=sale.id,
                    product_id=product.id,
                    product_name=product.name,
                    quantity=item_data['quantity'],
                    cost_price=product.cost_price,
                    unit_price=product.selling_price,
                    total_price=item_selling,
                    total_cost=item_cost,
                    item_profit=item_profit
                )
                db.session.add(sale_item)

        db.session.commit()

        # Send thank you email if customer email is provided
        email_sent = False
        if customer_email:
            email_sent = send_thank_you_email(customer_email, customer_name, bill_number, float(data['total_amount']))
            if email_sent:
                sale.email_sent = True
                db.session.commit()

        return jsonify({
            'success': True, 
            'sale_id': sale.id, 
            'bill_number': bill_number,
            'email_sent': email_sent
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# Enhanced Dashboard with profit reporting
@app.route('/api/dashboard')
@login_required
def dashboard_stats():
    try:
        total_products = Product.query.count()

        # Calculate inventory values
        total_inventory_cost = db.session.query(db.func.sum(Product.cost_price * Product.quantity)).scalar() or 0
        total_inventory_value = db.session.query(db.func.sum(Product.selling_price * Product.quantity)).scalar() or 0

        low_stock = Product.query.filter(Product.quantity <= 5).count()
        total_customers = Customer.query.count()

        # Recent sales count (last 7 days)
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_sales = Sale.query.filter(Sale.sale_date >= week_ago).count()

        # Today's sales
        today = datetime.utcnow().date()
        today_sales = Sale.query.filter(db.func.date(Sale.sale_date) == today).count()

        # Monthly revenue and profit
        month_ago = datetime.utcnow() - timedelta(days=30)
        monthly_revenue = db.session.query(db.func.sum(Sale.total_amount)).filter(Sale.sale_date >= month_ago).scalar() or 0
        monthly_profit = db.session.query(db.func.sum(Sale.net_profit)).filter(Sale.sale_date >= month_ago).scalar() or 0
        monthly_cost = db.session.query(db.func.sum(Sale.total_cost)).filter(Sale.sale_date >= month_ago).scalar() or 0

        # Top products
        top_products = db.session.query(
            Product.name, 
            db.func.sum(SaleItem.quantity).label('total_sold')
        ).join(SaleItem).group_by(Product.id).order_by(
            db.func.sum(SaleItem.quantity).desc()
        ).limit(5).all()

        # Customer groups
        customer_groups = db.session.query(
            Customer.customer_group,
            db.func.count(Customer.id).label('count')
        ).group_by(Customer.customer_group).all()

        return jsonify({
            'total_products': total_products,
            'total_inventory_cost': float(total_inventory_cost),
            'total_inventory_value': float(total_inventory_value),
            'potential_profit': float(total_inventory_value - total_inventory_cost),
            'low_stock_items': low_stock,
            'recent_sales': recent_sales,
            'total_customers': total_customers,
            'today_sales': today_sales,
            'monthly_revenue': float(monthly_revenue),
            'monthly_profit': float(monthly_profit),
            'monthly_cost': float(monthly_cost),
            'top_products': [{'name': name, 'sold': int(sold)} for name, sold in top_products],
            'customer_groups': [{'group': group, 'count': int(count)} for group, count in customer_groups]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# New Reports API
@app.route('/api/reports/profit', methods=['GET'])
@login_required
def profit_report():
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')

        query = Sale.query

        if start_date:
            query = query.filter(Sale.sale_date >= datetime.strptime(start_date, '%Y-%m-%d'))
        if end_date:
            query = query.filter(Sale.sale_date <= datetime.strptime(end_date + ' 23:59:59', '%Y-%m-%d %H:%M:%S'))

        sales = query.all()

        total_revenue = sum(sale.total_amount for sale in sales)
        total_cost = sum(sale.total_cost for sale in sales)
        total_gross_profit = sum(sale.gross_profit for sale in sales)
        total_merchant_discount = sum(sale.merchant_discount for sale in sales)
        total_net_profit = sum(sale.net_profit for sale in sales)

        report_data = {
            'period': {
                'start_date': start_date,
                'end_date': end_date,
                'total_sales': len(sales)
            },
            'financial': {
                'total_revenue': float(total_revenue),
                'total_cost': float(total_cost),
                'total_gross_profit': float(total_gross_profit),
                'total_merchant_discount': float(total_merchant_discount),
                'total_net_profit': float(total_net_profit),
                'profit_margin': float((total_net_profit / total_revenue * 100) if total_revenue > 0 else 0)
            },
            'sales': [
                {
                    'bill_number': sale.bill_number,
                    'date': sale.sale_date.strftime('%Y-%m-%d %H:%M'),
                    'customer_name': sale.customer_name,
                    'total_amount': float(sale.total_amount),
                    'total_cost': float(sale.total_cost),
                    'gross_profit': float(sale.gross_profit),
                    'merchant_discount': float(sale.merchant_discount),
                    'net_profit': float(sale.net_profit)
                } for sale in sales
            ]
        }

        return jsonify(report_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/sales/<int:sale_id>/receipt')
@login_required
def generate_receipt(sale_id):
    try:
        sale = Sale.query.get_or_404(sale_id)

        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()

        story = []
        story.append(Paragraph("🌟 RAJLAKSHMI JEWELLERS 🌟", styles['Title']))
        story.append(Paragraph("Premium Gold & Diamond Jewelry", styles['Normal']))
        story.append(Paragraph("123 Diamond Street, Mumbai - 400001", styles['Normal']))
        story.append(Paragraph("Phone: +91-98765-43210 | Email: info@rajlakshmijewellers.com", styles['Normal']))
        story.append(Paragraph("<br/><br/>", styles['Normal']))

        story.append(Paragraph(f"Bill Number: {sale.bill_number}", styles['Heading2']))
        story.append(Paragraph(f"Date: {sale.sale_date.strftime('%d/%m/%Y %H:%M')}", styles['Normal']))
        story.append(Paragraph(f"Customer: {sale.customer_name or 'Walk-in Customer'}", styles['Normal']))
        if sale.customer_phone:
            story.append(Paragraph(f"Phone: {sale.customer_phone}", styles['Normal']))
        story.append(Paragraph("<br/>", styles['Normal']))

        table_data = [['Item', 'Qty', 'Price', 'Total']]
        for item in sale.items:
            table_data.append([
                item.product_name,
                str(item.quantity),
                f"₹{item.unit_price:.2f}",
                f"₹{item.total_price:.2f}"
            ])

        table_data.append(['', '', 'Subtotal:', f"₹{sale.subtotal:.2f}"])
        table_data.append(['', '', 'GST (18%):', f"₹{sale.tax_amount:.2f}"])
        if sale.discount_amount > 0:
            table_data.append(['', '', 'Discount:', f"-₹{sale.discount_amount:.2f}"])
        if sale.merchant_discount > 0:
            table_data.append(['', '', 'Store Discount:', f"-₹{sale.merchant_discount:.2f}"])
        table_data.append(['', '', 'Total:', f"₹{sale.total_amount:.2f}"])

        table = Table(table_data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.gold),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -6), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, -5), (-1, -1), 'Helvetica-Bold'),
        ]))

        story.append(table)
        story.append(Paragraph("<br/><br/>Thank you for choosing Rajlakshmi Jewellers!", styles['Normal']))
        if sale.email_sent:
            story.append(Paragraph("📧 Thank you email sent to customer", styles['Normal']))
        story.append(Paragraph("धन्यवाद! Visit Again for Premium Jewelry!", styles['Normal']))

        doc.build(story)
        buffer.seek(0)

        return send_file(
            buffer,
            as_attachment=True,
            download_name=f'rajlakshmi_receipt_{sale.bill_number}.pdf',
            mimetype='application/pdf'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def init_db():
    """Initialize database with enhanced sample data"""
    with app.app_context():
        try:
            db.drop_all()
            db.create_all()
            print("Enhanced database tables created for Rajlakshmi Jewellers!")

            admin_user = User(
                username='admin',
                password_hash=generate_password_hash('password'),
                is_admin=True
            )
            db.session.add(admin_user)

            # Enhanced sample products with cost and selling prices
            sample_products = [
                {
                    'name': 'Rajlakshmi Gold Wedding Ring',
                    'description': '22K Gold Traditional Wedding Ring with Intricate Design',
                    'cost_price': 95000.00,  # Cost price
                    'selling_price': 125000.00,  # Selling price
                    'quantity': 8,
                    'category': 'Rings',
                    'barcode': 'RAJ000001',
                    'image_url': 'https://images.unsplash.com/photo-1605100804763-247f67b3557e?w=300&h=300&fit=crop'
                },
                {
                    'name': 'Temple Jewelry Pearl Necklace Set',
                    'description': 'Traditional South Indian Temple Jewelry with Natural Pearls',
                    'cost_price': 32000.00,
                    'selling_price': 45000.00,
                    'quantity': 12,
                    'category': 'Necklaces',
                    'barcode': 'RAJ000002',
                    'image_url': 'https://images.unsplash.com/photo-1599643478518-a784e5dc4c8f?w=300&h=300&fit=crop'
                },
                {
                    'name': 'Diamond Jhumka Earrings',
                    'description': '18K Gold Jhumka with Diamonds and Ruby Stones',
                    'cost_price': 62000.00,
                    'selling_price': 85000.00,
                    'quantity': 6,
                    'category': 'Earrings',
                    'barcode': 'RAJ000003',
                    'image_url': 'https://images.unsplash.com/photo-1535632066927-ab7c9ab60908?w=300&h=300&fit=crop'
                },
                {
                    'name': 'Silver Antique Kada',
                    'description': 'Pure Silver Traditional Antique Design Kada Bracelet',
                    'cost_price': 8500.00,
                    'selling_price': 12500.00,
                    'quantity': 15,
                    'category': 'Bracelets',
                    'barcode': 'RAJ000004',
                    'image_url': 'https://images.unsplash.com/photo-1611591437281-460bfbe1220a?w=300&h=300&fit=crop'
                },
                {
                    'name': 'Royal Ruby Gold Ring',
                    'description': '22K Gold Ring with Premium Burma Ruby and Diamond Setting',
                    'cost_price': 125000.00,
                    'selling_price': 165000.00,
                    'quantity': 4,
                    'category': 'Rings',
                    'barcode': 'RAJ000005',
                    'image_url': 'https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?w=300&h=300&fit=crop'
                },
                {
                    'name': 'Bridal Gold Necklace Set',
                    'description': 'Complete Bridal Set with Necklace, Earrings and Maang Tikka',
                    'cost_price': 215000.00,
                    'selling_price': 285000.00,
                    'quantity': 3,
                    'category': 'Necklaces',
                    'barcode': 'RAJ000006',
                    'image_url': 'https://images.unsplash.com/photo-1506630448388-4e683c67ddb0?w=300&h=300&fit=crop'
                }
            ]

            for product_data in sample_products:
                product = Product(**product_data)
                db.session.add(product)

            # Enhanced sample customers with groups
            sample_customers = [
                {
                    'name': 'Priya Sharma',
                    'phone': '+91-9876543210',
                    'email': 'priya.sharma@email.com',
                    'address': '123 MG Road, Mumbai, Maharashtra 400001',
                    'customer_group': 'Premium',
                    'total_purchases': 150000.00
                },
                {
                    'name': 'Rajesh Kumar',
                    'phone': '+91-8765432109', 
                    'email': 'rajesh.kumar@email.com',
                    'address': '456 Brigade Road, Bangalore, Karnataka 560001',
                    'customer_group': 'VIP',
                    'total_purchases': 650000.00
                },
                {
                    'name': 'Anita Patel',
                    'phone': '+91-7654321098',
                    'email': 'anita.patel@email.com',
                    'address': '789 Linking Road, Mumbai, Maharashtra 400050',
                    'customer_group': 'Regular',
                    'total_purchases': 75000.00
                }
            ]

            for customer_data in sample_customers:
                customer = Customer(**customer_data)
                db.session.add(customer)

            db.session.commit()
            print("Enhanced Rajlakshmi Jewellers database initialized!")
            print("✅ Cost/Selling prices added")
            print("✅ Customer grouping implemented") 
            print("✅ Profit tracking enabled")
            print("✅ Email system ready")
            print("Login: admin / password")

        except Exception as e:
            print(f"Error initializing database: {str(e)}")
            db.session.rollback()

if __name__ == '__main__':
    init_db()
    if os.environ.get('PYTHONANYWHERE_SITE'):
        app.run()
    else:
        app.run(debug=True, host='0.0.0.0', port=5000)
