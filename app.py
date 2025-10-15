#!/usr/bin/env python3
"""
Flask web application for PDF knowledge extraction.
"""

import os
import json
import tempfile
from flask import Flask, request, render_template, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
from pdf_knowledge_extractor import PDFKnowledgeExtractor
import logging

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Create upload directory
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize the PDF extractor
extractor = None

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def init_extractor():
    """Initialize the PDF extractor."""
    global extractor
    if extractor is None:
        try:
            extractor = PDFKnowledgeExtractor()
        except Exception as e:
            logging.error(f"Failed to initialize PDF extractor: {e}")
            return False
    return True

@app.route('/')
def index():
    """Serve the main page."""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle PDF file upload and processing."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Only PDF files are allowed.'}), 400
    
    try:
        # Initialize extractor if needed
        if not init_extractor():
            return jsonify({'error': 'Failed to initialize PDF processing system'}), 500
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Process the PDF
        result = extractor.process_pdf(filepath)
        
        # Clean up uploaded file
        os.remove(filepath)
        
        return jsonify(result)
        
    except Exception as e:
        logging.error(f"Error processing PDF: {e}")
        return jsonify({'error': f'Failed to process PDF: {str(e)}'}), 500

@app.route('/ask', methods=['POST'])
def ask_question():
    """Answer a question about a previously processed PDF."""
    data = request.get_json()
    
    if not data or 'text' not in data or 'question' not in data:
        return jsonify({'error': 'Text and question are required'}), 400
    
    try:
        if not init_extractor():
            return jsonify({'error': 'Failed to initialize PDF processing system'}), 500
        
        result = extractor.answer_question(data['text'], data['question'])
        return jsonify(result)
        
    except Exception as e:
        logging.error(f"Error answering question: {e}")
        return jsonify({'error': f'Failed to answer question: {str(e)}'}), 500

@app.route('/health')
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    # Set up logging
    logging.basicConfig(level=logging.INFO)
    
    # Run the app
    app.run(host='0.0.0.0', port=5000, debug=True)