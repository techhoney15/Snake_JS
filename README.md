# PDF Knowledge Extractor

A powerful Python-based system for extracting comprehensive knowledge from PDF documents. This tool can extract text, generate summaries, identify key sentences, extract named entities, find keywords, and answer questions about PDF content.

## Features

- **Text Extraction**: Uses multiple PDF processing libraries (PyPDF2, pdfplumber, PyMuPDF) for robust text extraction
- **Intelligent Summarization**: Generates concise summaries using BART transformer model
- **Key Sentence Extraction**: Identifies the most important sentences using sentence embeddings
- **Named Entity Recognition**: Extracts people, organizations, locations, dates, and other entities
- **Keyword Extraction**: Finds the most relevant keywords using frequency analysis
- **Question Answering**: Answer specific questions about the PDF content
- **Web Interface**: Beautiful, responsive web UI for easy PDF upload and processing
- **Command Line Tool**: Process PDFs from the command line
- **Metadata Extraction**: Extracts document metadata (title, author, creation date, etc.)

## Installation

### Quick Setup

1. Clone or download this repository
2. Run the setup script:
   ```bash
   ./setup.sh
   ```

### Manual Setup

1. Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Download spaCy English model:
   ```bash
   python -m spacy download en_core_web_sm
   ```

## Usage

### Web Interface

1. Start the Flask application:
   ```bash
   python app.py
   ```

2. Open your browser and go to `http://localhost:5000`

3. Upload a PDF file and click "Extract Knowledge"

4. View the extracted information and ask questions about the content

### Command Line Interface

Process a single PDF file:
```bash
python pdf_knowledge_extractor.py document.pdf --output results.json
```

Ask a question about the PDF:
```bash
python pdf_knowledge_extractor.py document.pdf --question "What is this document about?"
```

### Python API

```python
from pdf_knowledge_extractor import PDFKnowledgeExtractor

# Initialize the extractor
extractor = PDFKnowledgeExtractor()

# Process a PDF file
result = extractor.process_pdf("document.pdf")

# Access different types of extracted information
print("Summary:", result["summary"])
print("Key sentences:", result["key_sentences"])
print("Entities:", result["entities"])
print("Keywords:", result["keywords"])

# Ask a question
qa_result = extractor.answer_question(result["text"], "What is the main topic?")
print("Answer:", qa_result["answer"])
```

## Output Format

The system returns a comprehensive JSON object containing:

```json
{
  "metadata": {
    "num_pages": 10,
    "title": "Document Title",
    "author": "Author Name",
    "creation_date": "2024-01-01",
    ...
  },
  "text": "Full extracted text...",
  "summary": "Generated summary...",
  "key_sentences": ["Important sentence 1", "Important sentence 2", ...],
  "entities": {
    "PERSON": ["John Doe", "Jane Smith"],
    "ORG": ["Company Inc", "University"],
    "GPE": ["United States", "New York"],
    ...
  },
  "keywords": ["keyword1", "keyword2", ...],
  "statistics": {
    "word_count": 1500,
    "character_count": 8500,
    "sentence_count": 75
  }
}
```

## Requirements

- Python 3.8+
- 4GB+ RAM (for AI models)
- Internet connection (for downloading models)

## Dependencies

- **PyPDF2**: PDF text extraction
- **pdfplumber**: Advanced PDF processing
- **PyMuPDF**: High-performance PDF processing
- **transformers**: Hugging Face transformers for AI models
- **sentence-transformers**: Sentence embedding models
- **spacy**: Natural language processing
- **nltk**: Text processing utilities
- **flask**: Web framework
- **flask-cors**: CORS support

## Troubleshooting

### Common Issues

1. **"spaCy English model not found"**
   - Run: `python -m spacy download en_core_web_sm`

2. **Out of memory errors**
   - The AI models require significant RAM
   - Try processing smaller PDFs or use a machine with more memory

3. **PDF text extraction fails**
   - Some PDFs may be image-based or have complex layouts
   - The system tries multiple extraction methods automatically

4. **Model download fails**
   - Ensure you have a stable internet connection
   - Some models are large (1GB+) and may take time to download

### Performance Tips

- For large PDFs, consider splitting them into smaller chunks
- The first run will be slower due to model downloads
- Subsequent runs will be faster as models are cached

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests.

## Support

If you encounter any issues or have questions, please check the troubleshooting section above or create an issue in the repository.