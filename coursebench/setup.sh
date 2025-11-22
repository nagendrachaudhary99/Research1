#!/bin/bash
# CourseBench Complete Setup Script
# This script sets up everything you need to run CourseBench

echo "🎓 CourseBench Setup Script"
echo "=========================="
echo ""

# Check if Python is installed
echo "🔍 Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ from python.org"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✅ Python $PYTHON_VERSION found"

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ Please run this script from the coursebench directory"
    echo "   cd /path/to/coursebench"
    echo "   ./setup.sh"
    exit 1
fi

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
if [ -d ".venv" ]; then
    echo "⚠️  Virtual environment already exists. Removing old one..."
    rm -rf .venv
fi

python3 -m venv .venv
if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment"
    exit 1
fi
echo "✅ Virtual environment created"

# Activate virtual environment
echo ""
echo "🔧 Activating virtual environment..."
source .venv/bin/activate
if [ $? -ne 0 ]; then
    echo "❌ Failed to activate virtual environment"
    exit 1
fi
echo "✅ Virtual environment activated"

# Upgrade pip
echo ""
echo "⬆️  Upgrading pip..."
pip install --upgrade pip
echo "✅ Pip upgraded"

# Install requirements
echo ""
echo "📚 Installing required packages..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "❌ Failed to install requirements"
    exit 1
fi
echo "✅ All packages installed successfully"

# Make scripts executable
echo ""
echo "🔧 Making scripts executable..."
chmod +x scripts/*.sh
chmod +x start_web.py
chmod +x demo_web.py
chmod +x stop_web.py
echo "✅ Scripts made executable"

# Test the installation
echo ""
echo "🧪 Testing installation..."
python -c "
import sys
try:
    import pandas, numpy, matplotlib, sklearn, fastapi, uvicorn
    print('✅ All packages imported successfully')
except ImportError as e:
    print(f'❌ Import error: {e}')
    sys.exit(1)
"

if [ $? -ne 0 ]; then
    echo "❌ Installation test failed"
    exit 1
fi

# Run quick demo
echo ""
echo "🚀 Running quick demo..."
bash scripts/quick_demo.sh
if [ $? -ne 0 ]; then
    echo "❌ Quick demo failed"
    exit 1
fi

echo ""
echo "🎉 Setup Complete!"
echo "=================="
echo ""
echo "✅ Virtual environment created and activated"
echo "✅ All packages installed"
echo "✅ Scripts made executable"
echo "✅ Quick demo ran successfully"
echo ""
echo "🚀 You're ready to use CourseBench!"
echo ""
echo "Next steps:"
echo "1. Run full experiment: bash scripts/run_all.sh"
echo "2. Start web interface: python start_web.py"
echo "3. Open browser to: http://localhost:8000"
echo "4. Read the documentation: README.md"
echo ""
echo "📚 For detailed instructions, see:"
echo "   - README.md (complete guide)"
echo "   - BEGINNER_GUIDE.md (step-by-step)"
echo "   - WEB_UI.md (web interface guide)"
echo ""
echo "🎓 Happy researching!"
