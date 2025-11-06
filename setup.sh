#!/bin/bash

echo "🚀 EventLite Setup Script"
echo "========================="
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv .venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📥 Installing requirements..."
pip install -r requirements.txt

# Run migrations
echo "🗄️  Running database migrations..."
python manage.py makemigrations
python manage.py migrate

# Create static directory if it doesn't exist
mkdir -p static/js

echo ""
echo "✅ Setup complete!"
echo ""
echo "📝 Next steps:"
echo "   1. Activate virtual environment: source .venv/bin/activate"
echo "   2. (Optional) Create superuser: python manage.py createsuperuser"
echo "   3. Run server: python manage.py runserver"
echo "   4. Visit: http://127.0.0.1:8000"
echo ""
echo "📚 For more info, see README.md"

