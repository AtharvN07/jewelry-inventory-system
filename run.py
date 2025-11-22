#!/usr/bin/env python3
"""
🌟 Rajlakshmi Jewellers - Advanced Inventory Management System v3.0 🌟
Premium Gold & Diamond Jewelry Management with Profit Tracking
"""
import os
import sys

def main():
    print("🌟" + "="*70 + "🌟")
    print("  RAJLAKSHMI JEWELLERS - ADVANCED INVENTORY SYSTEM v3.0")
    print("🌟" + "="*70 + "🌟")
    print("💎 Premium Gold & Diamond Jewelry Management")
    print("🇮🇳 Currency: Indian Rupees (₹) with 18% GST")
    print("📊 NEW: Cost/Selling Price & Profit Tracking")
    print("👥 NEW: Customer Grouping & Email Receipts")
    print("📱 NEW: Hardware Barcode Scanner Support")
    print("📈 NEW: Advanced P&L Reports with CSV Export")
    print()

    # Check Python version
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher required!")
        print("📥 Download from: https://python.org")
        sys.exit(1)

    # Check if virtual environment is activated
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️  Warning: Virtual environment not detected!")
        print("💡 Recommended: python -m venv venv && activate venv")
        print()

    # Check if requirements are installed
    try:
        import flask
        import flask_sqlalchemy
        import flask_login
        import flask_mail
        print("✅ Flask dependencies found")
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("📦 Please install: pip install -r requirements.txt")
        sys.exit(1)

    # Import and run the app
    try:
        from app import app
        print()
        print("🌐 Rajlakshmi Jewellers v3.0 Starting...")
        print("📍 Open your browser: http://localhost:5000")
        print("🔑 Login: admin / password")
        print()
        print("✨ NEW v3.0 Features to Test:")
        print("   🔹 Add products with cost/selling prices")
        print("   🔹 View profit margins and analytics")
        print("   🔹 Test hardware barcode scanner")
        print("   🔹 Send email receipts to customers")
        print("   🔹 Generate P&L reports with filters")
        print("   🔹 Use merchant discounts in billing")
        print("   🔹 View customer groups and tiers")
        print("   🔹 Export reports to CSV")
        print()
        print("⏹️  Press Ctrl+C to stop the server")
        print("-" * 72)

        app.run(debug=True, host='0.0.0.0', port=5000)
    except Exception as e:
        print(f"❌ Error starting Rajlakshmi system: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
