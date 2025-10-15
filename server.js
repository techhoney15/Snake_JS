const express = require('express');
const multer = require('multer');
const pdfParse = require('pdf-parse');
const cors = require('cors');
const path = require('path');
const fs = require('fs');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.static('public'));

// Configure multer for file uploads
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    const uploadDir = 'uploads';
    if (!fs.existsSync(uploadDir)) {
      fs.mkdirSync(uploadDir);
    }
    cb(null, uploadDir);
  },
  filename: (req, file, cb) => {
    const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1E9);
    cb(null, file.fieldname + '-' + uniqueSuffix + path.extname(file.originalname));
  }
});

const upload = multer({
  storage: storage,
  limits: {
    fileSize: 10 * 1024 * 1024 // 10MB limit
  },
  fileFilter: (req, file, cb) => {
    if (file.mimetype === 'application/pdf') {
      cb(null, true);
    } else {
      cb(new Error('Only PDF files are allowed!'), false);
    }
  }
});

// Helper function to extract key information from text
function extractKeyInformation(text) {
  const lines = text.split('\n').filter(line => line.trim().length > 0);
  
  // Extract potential titles (first few lines, capitalized text)
  const titles = lines.slice(0, 5).filter(line => 
    line.length < 100 && 
    (line.toUpperCase() === line || line.split(' ').length < 10)
  );

  // Extract sentences that might contain key information
  const sentences = text.match(/[^\.!?]+[\.!?]+/g) || [];
  
  // Find sentences with keywords that indicate important information
  const keywordPatterns = [
    /\b(conclusion|summary|result|finding|important|key|main|primary|significant)\b/i,
    /\b(objective|purpose|goal|aim)\b/i,
    /\b(method|methodology|approach|technique)\b/i,
    /\b(data|statistics|number|percent|rate)\b/i
  ];

  const keyInformation = sentences.filter(sentence => 
    keywordPatterns.some(pattern => pattern.test(sentence))
  ).slice(0, 10);

  // Extract potential dates
  const dates = text.match(/\b\d{1,2}\/\d{1,2}\/\d{4}\b|\b\d{4}-\d{2}-\d{2}\b|\b\w+ \d{1,2}, \d{4}\b/g) || [];

  // Extract potential numbers/statistics
  const numbers = text.match(/\b\d+(?:\.\d+)?%|\$\d+(?:,\d{3})*(?:\.\d{2})?|\b\d+(?:,\d{3})*\b/g) || [];

  return {
    titles: titles.slice(0, 3),
    keyInformation: keyInformation.slice(0, 5),
    dates: [...new Set(dates)].slice(0, 5),
    numbers: [...new Set(numbers)].slice(0, 10),
    wordCount: text.split(/\s+/).length,
    pageCount: (text.match(/\f/g) || []).length + 1
  };
}

// Helper function to create a summary
function createSummary(text, maxLength = 500) {
  const sentences = text.match(/[^\.!?]+[\.!?]+/g) || [];
  if (sentences.length === 0) return text.substring(0, maxLength);

  let summary = '';
  for (const sentence of sentences) {
    if (summary.length + sentence.length > maxLength) break;
    summary += sentence.trim() + ' ';
  }

  return summary.trim() || text.substring(0, maxLength);
}

// Routes

// Serve the main HTML page
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

// Upload and process PDF
app.post('/api/upload-pdf', upload.single('pdf'), async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({ error: 'No PDF file uploaded' });
    }

    const pdfBuffer = fs.readFileSync(req.file.path);
    const pdfData = await pdfParse(pdfBuffer);

    // Extract text content
    const extractedText = pdfData.text;

    // Extract key information
    const keyInfo = extractKeyInformation(extractedText);

    // Create summary
    const summary = createSummary(extractedText);

    // Clean up uploaded file
    fs.unlinkSync(req.file.path);

    const result = {
      filename: req.file.originalname,
      extractedText: extractedText,
      summary: summary,
      keyInformation: keyInfo,
      metadata: {
        pages: pdfData.numpages,
        info: pdfData.info || {}
      },
      processingTime: new Date().toISOString()
    };

    res.json(result);

  } catch (error) {
    console.error('Error processing PDF:', error);
    
    // Clean up file if it exists
    if (req.file && fs.existsSync(req.file.path)) {
      fs.unlinkSync(req.file.path);
    }
    
    res.status(500).json({ 
      error: 'Failed to process PDF', 
      details: error.message 
    });
  }
});

// Get processing status
app.get('/api/status', (req, res) => {
  res.json({ 
    status: 'running',
    timestamp: new Date().toISOString(),
    version: '1.0.0'
  });
});

// Error handling middleware
app.use((error, req, res, next) => {
  if (error instanceof multer.MulterError) {
    if (error.code === 'LIMIT_FILE_SIZE') {
      return res.status(400).json({ error: 'File too large. Maximum size is 10MB.' });
    }
  }
  
  console.error('Server error:', error);
  res.status(500).json({ error: 'Internal server error' });
});

// Start server
app.listen(PORT, () => {
  console.log(`PDF Knowledge Extractor server running on http://localhost:${PORT}`);
  console.log('Upload PDF files to extract knowledge and key information');
});

module.exports = app;