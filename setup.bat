@echo off
echo 🚀 EventLite Setup Script (Windows)
echo ====================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8 or higher.
    exit /b 1
)

echo ✅ Python found
echo.

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv .venv

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call .venv\Scripts\activate.bat

REM Upgrade pip
echo ⬆️  Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo 📥 Installing requirements...
pip install -r requirements.txt

REM Run migrations
echo 🗄️  Running database migrations...
python manage.py makemigrations
python manage.py migrate

REM Create static directory if it doesn't exist
if not exist "static\js" mkdir static\js

echo.
echo ✅ Setup complete!
echo.
echo 📝 Next steps:
echo    1. Activate virtual environment: .venv\Scripts\activate.bat
echo    2. (Optional) Create superuser: python manage.py createsuperuser
echo    3. Run server: python manage.py runserver
echo    4. Visit: http://127.0.0.1:8000
echo.
echo 📚 For more info, see README.md
pause

