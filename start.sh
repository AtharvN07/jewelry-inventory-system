#!/bin/bash
echo "🌟==================================================================🌟"
echo "  RAJLAKSHMI JEWELLERS - ADVANCED INVENTORY SYSTEM v3.0"
echo "🌟==================================================================🌟"
echo "💎 Premium Gold & Diamond Jewelry Management"
echo "🇮🇳 Currency: Indian Rupees (₹) with 18% GST"
echo "📊 NEW: Cost/Selling Price & Profit Tracking"
echo "👥 NEW: Customer Grouping & Email Receipts"
echo "📱 NEW: Hardware Barcode Scanner Support"
echo "📈 NEW: Advanced P&L Reports with CSV Export"
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found! Please install Python 3.7 or higher."
    echo "📥 Visit: https://python.org"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment for Rajlakshmi v3.0..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install requirements
echo "📋 Installing enhanced requirements (Flask-Mail, Chart.js support)..."
pip install -r requirements.txt

# Run the application
echo
echo "🌟 Starting Rajlakshmi Jewellers Advanced System v3.0..."
echo "🌐 Open your browser: http://localhost:5000"
echo "🔑 Login: admin / password"
echo
echo "✨ NEW v3.0 Features to Test:"
echo "   🔹 Cost/selling prices with profit margins"
echo "   🔹 Customer grouping and email receipts"
echo "   🔹 Hardware barcode scanner support"
echo "   🔹 Advanced P&L reports with CSV export"
echo "   🔹 Merchant discounts in billing"
echo "   🔹 Enhanced dashboard with charts"
echo
echo "⏹️  Press Ctrl+C to stop the server"
echo
python app.py
