from flask import Flask, request, render_template, jsonify
import os
from werkzeug.utils import secure_filename
import pdfplumber
import re

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'pdf'}

# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def extract_knowledge_from_pdf(file_path):
    """
    Extract knowledge from a PDF file including:
    - Full text content
    - Key sections and headings
    - Tables (if any)
    - Metadata
    """
    knowledge = {
        'text': '',
        'metadata': {},
        'headings': [],
        'tables': [],
        'key_points': [],
        'page_count': 0
    }
    
    try:
        with pdfplumber.open(file_path) as pdf:
            knowledge['page_count'] = len(pdf.pages)
            knowledge['metadata'] = pdf.metadata or {}
            
            all_text = []
            
            for page_num, page in enumerate(pdf.pages, 1):
                # Extract text
                page_text = page.extract_text()
                if page_text:
                    all_text.append(f"--- Page {page_num} ---\n{page_text}")
                    
                    # Extract potential headings (lines in ALL CAPS or with specific formatting)
                    lines = page_text.split('\n')
                    for line in lines:
                        line = line.strip()
                        if line and (line.isupper() or re.match(r'^[\d.]+\s+[A-Z]', line)):
                            if len(line) < 100:  # Likely a heading
                                knowledge['headings'].append({
                                    'page': page_num,
                                    'text': line
                                })
                
                # Extract tables
                tables = page.extract_tables()
                if tables:
                    for table_num, table in enumerate(tables, 1):
                        knowledge['tables'].append({
                            'page': page_num,
                            'table_num': table_num,
                            'data': table
                        })
            
            knowledge['text'] = '\n\n'.join(all_text)
            
            # Extract key points (sentences ending with important keywords)
            sentences = re.split(r'[.!?]\s+', knowledge['text'])
            important_keywords = ['important', 'critical', 'key', 'must', 'should', 'required', 
                                'note', 'conclusion', 'summary', 'objective', 'goal']
            for sentence in sentences:
                if any(keyword in sentence.lower() for keyword in important_keywords):
                    if len(sentence) < 300:  # Reasonable length for a key point
                        knowledge['key_points'].append(sentence.strip())
            
            # Limit key points to top 10
            knowledge['key_points'] = knowledge['key_points'][:10]
            
    except Exception as e:
        knowledge['error'] = str(e)
    
    return knowledge

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Extract knowledge from the PDF
        knowledge = extract_knowledge_from_pdf(filepath)
        
        # Clean up the uploaded file
        try:
            os.remove(filepath)
        except:
            pass
        
        return jsonify(knowledge)
    
    return jsonify({'error': 'Invalid file type. Only PDF files are allowed.'}), 400

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
