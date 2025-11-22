@echo off
echo 🌟====================================================================🌟
echo   RAJLAKSHMI JEWELLERS - ADVANCED INVENTORY SYSTEM v3.0
echo 🌟====================================================================🌟
echo 💎 Premium Gold ^& Diamond Jewelry Management
echo 🇮🇳 Currency: Indian Rupees (₹) with 18%% GST
echo 📊 NEW: Cost/Selling Price ^& Profit Tracking
echo 👥 NEW: Customer Grouping ^& Email Receipts  
echo 📱 NEW: Hardware Barcode Scanner Support
echo 📈 NEW: Advanced P^&L Reports with CSV Export
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python 3.7 or higher.
    echo 📥 Download from: https://python.org
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo 📦 Creating virtual environment for Rajlakshmi v3.0...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install requirements
echo 📋 Installing enhanced requirements (Flask-Mail, Chart.js support)...
pip install -r requirements.txt

REM Run the application
echo.
echo 🌟 Starting Rajlakshmi Jewellers Advanced System v3.0...
echo 🌐 Open your browser: http://localhost:5000
echo 🔑 Login: admin / password
echo.
echo ✨ NEW v3.0 Features to Test:
echo    🔹 Cost/selling prices with profit margins
echo    🔹 Customer grouping and email receipts
echo    🔹 Hardware barcode scanner support
echo    🔹 Advanced P^&L reports with CSV export
echo    🔹 Merchant discounts in billing
echo    🔹 Enhanced dashboard with charts
echo.
echo ⏹️  Press Ctrl+C to stop the server
echo.
python app.py

pause
