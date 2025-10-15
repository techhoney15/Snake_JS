#!/bin/bash

echo "🚀 Setting up PDF Knowledge Extraction System..."

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install Python dependencies
echo "📚 Installing Python dependencies..."
pip install -r requirements.txt

# Download spaCy English model
echo "🌍 Downloading spaCy English model..."
python -m spacy download en_core_web_sm

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p uploads
mkdir -p logs

echo "✅ Setup complete!"
echo ""
echo "To start the application:"
echo "1. Activate the virtual environment: source venv/bin/activate"
echo "2. Run the Flask app: python app.py"
echo "3. Open your browser to: http://localhost:5000"
echo ""
echo "To use the command-line tool:"
echo "python pdf_knowledge_extractor.py <path_to_pdf> --output results.json"