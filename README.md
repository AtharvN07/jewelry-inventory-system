# 🌟 Rajlakshmi Jewellers - Advanced Inventory Management System v3.0 🌟

## 🚀 NEW FEATURES ADDED (v3.0)

### 💰 **1. Cost Price & Selling Price Management**
- **Dual Pricing System**: Separate cost price and selling price for every product
- **Profit Margin Calculation**: Auto-calculated profit margins with color-coded indicators
- **Investment Tracking**: Track total investment (cost price) vs potential returns
- **Profit Analysis**: Real-time profit analysis on dashboard and reports

### 👥 **2. Enhanced Customer Grouping**
- **Phone-Based Grouping**: Customers automatically grouped by phone number
- **Customer Tiers**: Regular, Premium, VIP based on purchase history
- **Duplicate Detection**: Prevents duplicate customer entries with same phone
- **Group Management**: View and manage customer groups easily

### 📱 **3. Hardware Barcode Scanner Support**
- **USB Scanner Compatible**: Works with any USB barcode scanner machine
- **Auto-Focus Input**: Barcode input field always ready for scanning
- **Enter Key Processing**: Automatic product addition on barcode scan
- **Manual Override**: Manual barcode entry still available
- **Professional Scanner Interface**: Designed for retail checkout experience

### 📧 **4. Email Receipt System**
- **Automatic Thank You Emails**: Beautiful HTML emails sent to customers
- **Professional Templates**: Rajlakshmi branded email templates
- **Purchase Details**: Bill number, amount, date included in emails
- **Care Instructions**: Jewelry care tips included in emails
- **Email Status Tracking**: Track which customers received emails

### 📊 **5. Advanced Profit & Loss Reports**
- **Comprehensive P&L**: Complete profit and loss reporting
- **Total Investment**: Sum of all cost prices (money invested)
- **Gross Profit**: Revenue minus cost of goods sold
- **Net Profit**: Profit after merchant discounts and taxes
- **Date Range Filters**: Generate reports for any time period
- **CSV Export**: Export detailed reports to Excel/CSV
- **Profit Margin Analysis**: Percentage profit margins calculated

### 🛍️ **6. Merchant Discount System**
- **Shopkeeper Discounts**: Additional discount field in billing
- **Profit Impact**: Merchant discounts automatically reduce net profit
- **Professional Interface**: Dedicated merchant discount section
- **Receipt Integration**: Merchant discounts shown on receipts
- **Report Integration**: Discounts factored into profit calculations

## 🇮🇳 **Core Features (Maintained)**

### 💎 **Professional Rajlakshmi Branding**
- Complete branding throughout the system
- Beautiful animated login page with floating gems
- Gold, purple, and rose color scheme
- Professional receipts with company letterhead

### 📱 **Mobile-First Design**
- Responsive product management (cards on mobile, table on desktop)
- Touch-friendly interface
- Adaptive dashboard
- Mobile barcode scanning

### 🔐 **Security & Authentication**
- Secure login system
- Session management
- User authentication with Flask-Login

### 📦 **Complete Inventory Management**
- Product CRUD operations with image uploads
- Real-time stock tracking
- Low stock alerts
- Category-based organization
- Auto-generated barcodes (RAJ######)

### 🛒 **Professional Billing System**
- Shopping cart with quantity controls
- 18% GST calculation (Indian tax compliance)
- Customer information capture
- Professional PDF receipts
- Print functionality

### 📈 **Enhanced Dashboard**
- Real-time statistics with clickable cards
- Customer group distribution charts
- Top-selling products analysis
- Investment vs revenue tracking
- Profit margin monitoring

## 🎯 **Perfect For Indian Jewelry Stores**

### **Sample Pricing (Cost → Selling)**
- Rajlakshmi Gold Wedding Ring: ₹95,000 → ₹1,25,000 (31.6% margin)
- Temple Jewelry Pearl Set: ₹32,000 → ₹45,000 (40.6% margin)
- Diamond Jhumka Earrings: ₹62,000 → ₹85,000 (37.1% margin)
- Silver Antique Kada: ₹8,500 → ₹12,500 (47.1% margin)

### **Customer Groups**
- **Regular**: New customers (₹0 - ₹1,00,000)
- **Premium**: Valued customers (₹1,00,000 - ₹5,00,000)
- **VIP**: Top customers (₹5,00,000+)

## 🚀 **Quick Start Guide**

### **Windows (Super Easy):**
```cmd
1. Download rajlakshmi-jewellers-v3-advanced.zip
2. Extract folder
3. Double-click start.bat
4. Browser opens automatically
5. Login: admin / password
6. Test all new features!
```

### **Mac/Linux:**
```bash
1. Download rajlakshmi-jewellers-v3-advanced.zip
2. Extract folder
3. Open terminal in folder
4. Run: ./start.sh
5. Open: http://localhost:5000
6. Login: admin / password
```

## 🔑 **Login Credentials**
- **Username**: `admin`
- **Password**: `password`

## ✨ **Test All New Features**

### **1. Cost/Selling Price Management:**
- Go to "Add Product" tab
- Enter cost price (e.g., ₹50,000)
- Enter selling price (e.g., ₹75,000)
- See profit margin auto-calculated (50%)
- Add product and view in product list

### **2. Customer Grouping:**
- Go to "Customers" tab
- Click "View Groups" button
- Add customers with same phone number
- See automatic grouping and tier assignment

### **3. Hardware Barcode Scanner:**
- Go to "Billing" tab
- Connect USB barcode scanner to computer
- Scan any product barcode
- Product automatically added to cart

### **4. Email System:**
- In billing, enter customer email
- Complete a sale
- Customer receives beautiful thank you email
- Check email status in system

### **5. Advanced Reports:**
- Go to "Reports" tab
- Select date range
- Click "Generate Report"
- See detailed profit/loss analysis
- Export to CSV for Excel

### **6. Merchant Discount:**
- In billing, add items to cart
- Enter merchant discount amount
- See impact on total and profit calculations
- Complete sale and check receipt

## 🌐 **Free Deployment Options**

### **PythonAnywhere (Recommended):**
1. Upload all files to `/home/username/mysite/`
2. Rename `app.py` to `flask_app.py`
3. Install: `pip3.10 install --user -r requirements.txt`
4. Create Flask web app
5. Access: `https://username.pythonanywhere.com`

### **Email Setup (Optional):**
- Create Gmail app password
- Update email settings in `app.py`
- Enable email receipts for customers

## 📊 **Business Intelligence**

### **Dashboard Analytics:**
- **Total Investment**: Money spent on inventory (cost price)
- **Inventory Value**: Potential revenue (selling price)
- **Potential Profit**: Maximum profit if all sold at MRP
- **Actual Profit**: Real profit after discounts and costs
- **Customer Analytics**: Group distribution and purchase patterns
- **Product Performance**: Top-selling items and profit margins

### **Report Features:**
- **Profit & Loss**: Complete P&L statements
- **Date Filtering**: Analyze any time period
- **Merchant Impact**: See how discounts affect profitability
- **Export Capability**: CSV export for accounting software
- **Visual Analytics**: Charts and graphs for better insights

## 🛠️ **Technical Enhancements**

### **New Dependencies:**
- **Flask-Mail**: Email functionality
- **Chart.js**: Dashboard charts and analytics
- **Enhanced Database**: Cost price, profit tracking, email status
- **Advanced Calculations**: Profit margins, group assignments

### **Database Schema Updates:**
- Products: `cost_price`, `selling_price`, `profit_margin`
- Customers: `customer_group`, `total_orders`, `last_visit`
- Sales: `merchant_discount`, `total_cost`, `gross_profit`, `net_profit`, `email_sent`
- Sale Items: `cost_price`, `total_cost`, `item_profit`

## 🔧 **Hardware Compatibility**

### **Barcode Scanners:**
- **USB Scanners**: All standard USB barcode scanners
- **Bluetooth Scanners**: Most Bluetooth models
- **Wedge Scanners**: Keyboard wedge compatible
- **2D Scanners**: QR codes and 2D barcodes supported

### **Receipt Printers:**
- **Thermal Printers**: 80mm thermal receipt printers
- **Impact Printers**: Dot matrix printers
- **Standard Printers**: Any printer connected to computer

## 📞 **Support & Updates**

### **v3.0 New Features Working:**
✅ Cost price and selling price management  
✅ Customer grouping by phone number  
✅ Hardware barcode scanner compatibility  
✅ Email receipt system with templates  
✅ Advanced profit & loss reports  
✅ Merchant discount in billing  
✅ Enhanced dashboard with charts  
✅ Mobile responsive design maintained  
✅ All previous features preserved  

### **Business Benefits:**
🔹 **Better Profit Tracking**: Know exactly how much profit you make  
🔹 **Professional Customer Service**: Automated thank you emails  
🔹 **Efficient Operations**: Hardware scanner support for faster billing  
🔹 **Data-Driven Decisions**: Comprehensive reports and analytics  
🔹 **Customer Loyalty**: Tier-based customer management  
🔹 **Accurate Accounting**: Proper cost and profit tracking  

## 🎉 **Ready for Advanced Jewelry Store Management!**

**Rajlakshmi Jewellers Inventory Management System v3.0** is now a complete enterprise-grade solution perfect for:

- **Traditional Jewelry Stores** with modern POS needs
- **Modern Jewelry Boutiques** requiring profit analytics
- **Wholesale Jewelry Dealers** needing cost tracking
- **Multi-Location Jewelry Chains** (cloud deployment ready)
- **Family Jewelry Businesses** wanting professional systems

Complete with cost management, customer intelligence, hardware integration, email marketing, and comprehensive business reporting! 🇮🇳💎✨
