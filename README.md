# PDF Knowledge Extractor

A powerful web application that extracts knowledge and key information from PDF documents using advanced text processing techniques.

## Features

- 📄 **PDF Upload**: Drag-and-drop or click to upload PDF files (up to 10MB)
- 🔍 **Text Extraction**: Extract all text content from PDF documents
- 📊 **Knowledge Extraction**: Automatically identify and extract:
  - Document titles and headings
  - Key information and important points
  - Dates and temporal information
  - Numbers, statistics, and financial data
  - Document metadata (pages, word count, etc.)
- 📝 **Smart Summarization**: Generate concise summaries of document content
- 🎨 **Modern UI**: Beautiful, responsive interface with drag-and-drop functionality
- ⚡ **Fast Processing**: Efficient PDF parsing and text analysis

## Installation

### Prerequisites

- Node.js (v14 or higher)
- npm or yarn

### Setup

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Create environment file** (optional):
   ```bash
   cp .env.example .env
   ```
   Edit `.env` to add your OpenAI API key if you want enhanced AI-powered analysis.

4. **Start the server**:
   ```bash
   npm start
   ```
   
   For development with auto-reload:
   ```bash
   npm run dev
   ```

5. **Open your browser** and navigate to `http://localhost:3000`

## Usage

1. **Upload a PDF**: 
   - Drag and drop a PDF file onto the upload area, or
   - Click "Choose PDF File" to browse and select a file

2. **Wait for processing**: The system will extract text and analyze the content

3. **View results**:
   - **Document Overview**: Basic metadata (pages, word count, etc.)
   - **Summary**: Auto-generated summary of the document
   - **Key Information**: Extracted titles, key points, dates, and numbers
   - **Full Text**: Complete extracted text content

## API Endpoints

### POST /api/upload-pdf
Upload and process a PDF file.

**Request**: Multipart form data with `pdf` field containing the PDF file

**Response**:
```json
{
  "filename": "document.pdf",
  "extractedText": "Full extracted text...",
  "summary": "Document summary...",
  "keyInformation": {
    "titles": ["Title 1", "Title 2"],
    "keyInformation": ["Key point 1", "Key point 2"],
    "dates": ["2023-01-01", "January 1, 2023"],
    "numbers": ["100%", "$1,000", "25"],
    "wordCount": 1500,
    "pageCount": 5
  },
  "metadata": {
    "pages": 5,
    "info": {}
  }
}
```

### GET /api/status
Check server status.

**Response**:
```json
{
  "status": "running",
  "timestamp": "2023-01-01T00:00:00.000Z",
  "version": "1.0.0"
}
```

## Advanced Features

### Python Integration (Optional)

For enhanced text processing capabilities, you can set up the Python backend:

1. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Download spaCy model**:
   ```bash
   python -m spacy download en_core_web_sm
   ```

3. **Run Python service** (if implementing advanced NLP features):
   ```bash
   python pdf_processor.py
   ```

### Supported File Types

- PDF documents (`.pdf`)
- Maximum file size: 10MB
- Text-based PDFs (scanned images require OCR - not included in basic version)

## Technology Stack

- **Backend**: Node.js, Express.js
- **PDF Processing**: pdf-parse library
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **File Upload**: Multer middleware
- **Optional**: Python with spaCy, NLTK for advanced NLP

## Configuration

Environment variables (`.env` file):

```env
# Server Configuration
PORT=3000                    # Server port (default: 3000)

# Upload Configuration  
MAX_FILE_SIZE=10MB          # Maximum upload size
ALLOWED_EXTENSIONS=pdf      # Allowed file extensions

# OpenAI Integration (optional)
OPENAI_API_KEY=your_key     # For enhanced AI analysis
```

## Error Handling

The application handles various error scenarios:

- **File too large**: Files exceeding 10MB are rejected
- **Invalid file type**: Only PDF files are accepted
- **Processing errors**: Corrupted or unreadable PDFs show appropriate error messages
- **Server errors**: Network and server issues are gracefully handled

## Browser Compatibility

- Chrome (recommended)
- Firefox
- Safari
- Edge
- Mobile browsers (responsive design)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Troubleshooting

### Common Issues

1. **"File too large" error**: Ensure PDF is under 10MB
2. **"Processing failed" error**: Try with a different PDF file
3. **Server won't start**: Check if port 3000 is available
4. **Upload not working**: Ensure JavaScript is enabled in browser

### Getting Help

- Check the browser console for error messages
- Verify all dependencies are installed correctly
- Ensure the uploads directory has write permissions

## Future Enhancements

- OCR support for scanned documents
- Multi-language support
- Advanced AI-powered analysis
- Batch processing capabilities
- Export results to various formats
- Integration with cloud storage services