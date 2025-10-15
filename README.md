# PDF Knowledge Extractor

A web application that allows you to upload PDF documents and extract valuable knowledge from them.

## Features

- 📤 **Easy Upload**: Drag & drop or click to browse for PDF files
- 📊 **Comprehensive Extraction**: Extracts multiple types of information:
  - Full text content from all pages
  - Document metadata (title, author, subject, etc.)
  - Headings and document structure
  - Tables with data preservation
  - Key points and important sentences
- 🎨 **Beautiful UI**: Modern, responsive interface with smooth animations
- ⚡ **Fast Processing**: Quick extraction and analysis of PDF content
- 🔒 **Secure**: Files are processed and immediately deleted after extraction

## Installation

1. **Clone or navigate to the repository**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Open your browser** and navigate to:
   ```
   http://localhost:5000
   ```

## Usage

1. Click on the upload area or drag and drop a PDF file
2. Click "Extract Knowledge" button
3. Wait for the processing to complete
4. View the extracted information organized into sections:
   - **Document Information**: Metadata and page count
   - **Key Points**: Important sentences and highlights
   - **Headings & Structure**: Document organization
   - **Tables**: Extracted tabular data
   - **Full Text Content**: Complete text from all pages

## Supported File Types

- PDF files (`.pdf`)
- Maximum file size: 16MB

## Technology Stack

- **Backend**: Flask (Python web framework)
- **PDF Processing**: pdfplumber (text and table extraction)
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **File Handling**: Werkzeug (secure filename handling)

## How It Works

1. **Upload**: User uploads a PDF file through the web interface
2. **Processing**: The server uses pdfplumber to:
   - Extract text from each page
   - Identify headings and structure
   - Extract tables and preserve formatting
   - Analyze content for key points
   - Collect document metadata
3. **Display**: Results are formatted and displayed in an organized, readable format
4. **Cleanup**: The uploaded file is deleted after processing for security

## API Endpoints

### `GET /`
Returns the main upload page

### `POST /upload`
Processes the uploaded PDF file

**Request**: 
- Method: POST
- Content-Type: multipart/form-data
- Body: PDF file with key 'file'

**Response**:
```json
{
  "text": "Full extracted text...",
  "metadata": {
    "Title": "Document Title",
    "Author": "Author Name",
    ...
  },
  "headings": [
    {"page": 1, "text": "Heading Text"},
    ...
  ],
  "tables": [
    {"page": 1, "table_num": 1, "data": [[...]]},
    ...
  ],
  "key_points": ["Important point 1", ...],
  "page_count": 10
}
```

## Development

To run in development mode with auto-reload:

```bash
python app.py
```

The application runs on `http://0.0.0.0:5000` by default.

## Notes

- The application automatically creates an `uploads` folder for temporary storage
- Files are deleted immediately after processing to save disk space
- For production deployment, consider:
  - Using a production WSGI server (e.g., Gunicorn)
  - Setting up proper error logging
  - Implementing rate limiting
  - Adding authentication if needed

## License

This project is open source and available for use and modification.
