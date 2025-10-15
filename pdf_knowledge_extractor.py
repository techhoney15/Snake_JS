#!/usr/bin/env python3
"""
PDF Knowledge Extraction System
Extracts text, summaries, key points, and structured knowledge from PDF documents.
"""

import os
import sys
import json
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import argparse

# PDF processing libraries
import PyPDF2
import pdfplumber
import fitz  # PyMuPDF

# NLP and AI libraries
import nltk
from transformers import pipeline
import spacy
from sentence_transformers import SentenceTransformer

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

class PDFKnowledgeExtractor:
    """Main class for extracting knowledge from PDF documents."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """Initialize the PDF knowledge extractor."""
        self.logger = self._setup_logging()
        self.model_name = model_name
        
        # Initialize models
        self._initialize_models()
        
    def _setup_logging(self) -> logging.Logger:
        """Set up logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        return logging.getLogger(__name__)
    
    def _initialize_models(self):
        """Initialize NLP models for text processing."""
        try:
            self.logger.info("Loading sentence transformer model...")
            self.sentence_model = SentenceTransformer(self.model_name)
            
            self.logger.info("Loading summarization pipeline...")
            self.summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
            
            self.logger.info("Loading question answering pipeline...")
            self.qa_pipeline = pipeline("question-answering", model="distilbert-base-cased-distilled-squad")
            
            # Try to load spaCy model
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                self.logger.warning("spaCy English model not found. Install with: python -m spacy download en_core_web_sm")
                self.nlp = None
                
        except Exception as e:
            self.logger.error(f"Error initializing models: {e}")
            raise
    
    def extract_text_pypdf2(self, pdf_path: str) -> str:
        """Extract text using PyPDF2."""
        text = ""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            self.logger.error(f"PyPDF2 extraction failed: {e}")
        return text
    
    def extract_text_pdfplumber(self, pdf_path: str) -> str:
        """Extract text using pdfplumber."""
        text = ""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            self.logger.error(f"pdfplumber extraction failed: {e}")
        return text
    
    def extract_text_pymupdf(self, pdf_path: str) -> str:
        """Extract text using PyMuPDF."""
        text = ""
        try:
            doc = fitz.open(pdf_path)
            for page_num in range(doc.page_count):
                page = doc[page_num]
                text += page.get_text() + "\n"
            doc.close()
        except Exception as e:
            self.logger.error(f"PyMuPDF extraction failed: {e}")
        return text
    
    def extract_text(self, pdf_path: str) -> str:
        """Extract text from PDF using multiple methods for best results."""
        self.logger.info(f"Extracting text from {pdf_path}")
        
        # Try different extraction methods
        methods = [
            ("pdfplumber", self.extract_text_pdfplumber),
            ("PyMuPDF", self.extract_text_pymupdf),
            ("PyPDF2", self.extract_text_pypdf2)
        ]
        
        best_text = ""
        best_method = ""
        
        for method_name, method_func in methods:
            try:
                text = method_func(pdf_path)
                if len(text.strip()) > len(best_text.strip()):
                    best_text = text
                    best_method = method_name
            except Exception as e:
                self.logger.warning(f"{method_name} failed: {e}")
        
        self.logger.info(f"Best extraction method: {best_method}")
        return best_text
    
    def extract_metadata(self, pdf_path: str) -> Dict[str, Any]:
        """Extract metadata from PDF."""
        metadata = {}
        try:
            with pdfplumber.open(pdf_path) as pdf:
                metadata = {
                    'num_pages': len(pdf.pages),
                    'title': pdf.metadata.get('Title', ''),
                    'author': pdf.metadata.get('Author', ''),
                    'subject': pdf.metadata.get('Subject', ''),
                    'creator': pdf.metadata.get('Creator', ''),
                    'producer': pdf.metadata.get('Producer', ''),
                    'creation_date': str(pdf.metadata.get('CreationDate', '')),
                    'modification_date': str(pdf.metadata.get('ModDate', ''))
                }
        except Exception as e:
            self.logger.error(f"Metadata extraction failed: {e}")
        
        return metadata
    
    def extract_key_sentences(self, text: str, num_sentences: int = 5) -> List[str]:
        """Extract key sentences using sentence embeddings."""
        if not text.strip():
            return []
        
        # Split into sentences
        sentences = nltk.sent_tokenize(text)
        if len(sentences) <= num_sentences:
            return sentences
        
        # Get sentence embeddings
        embeddings = self.sentence_model.encode(sentences)
        
        # Calculate sentence importance (simple approach using embedding norms)
        sentence_scores = []
        for i, embedding in enumerate(embeddings):
            score = float(embedding.dot(embedding))  # L2 norm squared
            sentence_scores.append((score, i, sentences[i]))
        
        # Sort by score and return top sentences
        sentence_scores.sort(reverse=True)
        return [sent for _, _, sent in sentence_scores[:num_sentences]]
    
    def generate_summary(self, text: str, max_length: int = 150, min_length: int = 30) -> str:
        """Generate a summary of the text."""
        if not text.strip():
            return ""
        
        # Truncate text if too long for the model
        max_input_length = 1024
        if len(text) > max_input_length:
            text = text[:max_input_length]
        
        try:
            summary = self.summarizer(text, max_length=max_length, min_length=min_length, do_sample=False)
            return summary[0]['summary_text']
        except Exception as e:
            self.logger.error(f"Summarization failed: {e}")
            return ""
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract named entities from text."""
        if not self.nlp or not text.strip():
            return {}
        
        doc = self.nlp(text)
        entities = {
            'PERSON': [],
            'ORG': [],
            'GPE': [],  # Geopolitical entities
            'DATE': [],
            'MONEY': [],
            'PERCENT': [],
            'CARDINAL': [],
            'ORDINAL': []
        }
        
        for ent in doc.ents:
            if ent.label_ in entities:
                entities[ent.label_].append(ent.text)
        
        # Remove duplicates while preserving order
        for key in entities:
            entities[key] = list(dict.fromkeys(entities[key]))
        
        return entities
    
    def extract_keywords(self, text: str, num_keywords: int = 20) -> List[str]:
        """Extract keywords from text."""
        if not text.strip():
            return []
        
        # Simple keyword extraction using word frequency
        words = nltk.word_tokenize(text.lower())
        stop_words = set(nltk.corpus.stopwords.words('english'))
        
        # Filter out stop words and non-alphabetic words
        filtered_words = [word for word in words if word.isalpha() and word not in stop_words and len(word) > 2]
        
        # Count word frequencies
        word_freq = nltk.FreqDist(filtered_words)
        
        return [word for word, freq in word_freq.most_common(num_keywords)]
    
    def answer_question(self, text: str, question: str) -> Dict[str, Any]:
        """Answer a question about the text."""
        if not text.strip() or not question.strip():
            return {"answer": "", "confidence": 0.0}
        
        try:
            # Truncate text if too long
            max_length = 512
            if len(text) > max_length:
                text = text[:max_length]
            
            result = self.qa_pipeline(question=question, context=text)
            return {
                "answer": result['answer'],
                "confidence": result['score']
            }
        except Exception as e:
            self.logger.error(f"Question answering failed: {e}")
            return {"answer": "", "confidence": 0.0}
    
    def process_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """Process a PDF file and extract comprehensive knowledge."""
        self.logger.info(f"Processing PDF: {pdf_path}")
        
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        # Extract text
        text = self.extract_text(pdf_path)
        if not text.strip():
            self.logger.warning("No text extracted from PDF")
            return {"error": "No text could be extracted from the PDF"}
        
        # Extract metadata
        metadata = self.extract_metadata(pdf_path)
        
        # Generate summary
        summary = self.generate_summary(text)
        
        # Extract key sentences
        key_sentences = self.extract_key_sentences(text)
        
        # Extract entities
        entities = self.extract_entities(text)
        
        # Extract keywords
        keywords = self.extract_keywords(text)
        
        # Calculate text statistics
        word_count = len(text.split())
        char_count = len(text)
        sentence_count = len(nltk.sent_tokenize(text))
        
        return {
            "metadata": metadata,
            "text": text,
            "summary": summary,
            "key_sentences": key_sentences,
            "entities": entities,
            "keywords": keywords,
            "statistics": {
                "word_count": word_count,
                "character_count": char_count,
                "sentence_count": sentence_count
            }
        }

def main():
    """Main function for command-line usage."""
    parser = argparse.ArgumentParser(description="Extract knowledge from PDF documents")
    parser.add_argument("pdf_path", help="Path to the PDF file")
    parser.add_argument("--output", "-o", help="Output JSON file path")
    parser.add_argument("--question", "-q", help="Ask a question about the PDF content")
    
    args = parser.parse_args()
    
    try:
        extractor = PDFKnowledgeExtractor()
        result = extractor.process_pdf(args.pdf_path)
        
        if args.question:
            qa_result = extractor.answer_question(result["text"], args.question)
            result["qa_result"] = qa_result
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"Results saved to {args.output}")
        else:
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()