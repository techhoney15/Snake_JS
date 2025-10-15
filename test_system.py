#!/usr/bin/env python3
"""
Test script for the PDF Knowledge Extraction System
"""

import sys
import os
import tempfile
from pdf_knowledge_extractor import PDFKnowledgeExtractor

def create_test_pdf():
    """Create a simple test PDF for testing purposes."""
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        # Create a temporary PDF file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        temp_path = temp_file.name
        temp_file.close()
        
        # Create PDF content
        c = canvas.Canvas(temp_path, pagesize=letter)
        width, height = letter
        
        # Add title
        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, height - 100, "Test Document: Artificial Intelligence")
        
        # Add content
        c.setFont("Helvetica", 12)
        y_position = height - 150
        
        content = [
            "This is a test document about artificial intelligence and machine learning.",
            "Artificial intelligence (AI) is intelligence demonstrated by machines, in contrast to the natural intelligence displayed by humans and animals.",
            "Machine learning is a subset of artificial intelligence that focuses on algorithms that can learn from data.",
            "Deep learning is a subset of machine learning that uses neural networks with multiple layers.",
            "Natural language processing (NLP) is a field of AI that focuses on the interaction between computers and human language.",
            "Computer vision is a field of AI that enables computers to interpret and understand visual information from the world.",
            "The applications of AI include autonomous vehicles, medical diagnosis, financial trading, and many more.",
            "Ethical considerations in AI include bias, privacy, job displacement, and the need for responsible development."
        ]
        
        for line in content:
            c.drawString(100, y_position, line)
            y_position -= 20
        
        c.save()
        return temp_path
        
    except ImportError:
        print("ReportLab not available, creating a simple text-based test...")
        return None

def test_pdf_extractor():
    """Test the PDF extractor with a simple document."""
    print("🧪 Testing PDF Knowledge Extraction System...")
    
    try:
        # Initialize the extractor
        print("📚 Initializing PDF extractor...")
        extractor = PDFKnowledgeExtractor()
        print("✅ PDF extractor initialized successfully!")
        
        # Create a test PDF
        print("📄 Creating test PDF...")
        test_pdf_path = create_test_pdf()
        
        if test_pdf_path:
            print(f"✅ Test PDF created: {test_pdf_path}")
            
            # Process the PDF
            print("🔍 Processing PDF...")
            result = extractor.process_pdf(test_pdf_path)
            
            # Display results
            print("\n📊 EXTRACTION RESULTS:")
            print("=" * 50)
            
            print(f"📄 Pages: {result['metadata']['num_pages']}")
            print(f"📝 Word count: {result['statistics']['word_count']}")
            print(f"📏 Character count: {result['statistics']['character_count']}")
            print(f"📝 Sentence count: {result['statistics']['sentence_count']}")
            
            print(f"\n📋 Summary:")
            print(result['summary'])
            
            print(f"\n🔑 Key Sentences:")
            for i, sentence in enumerate(result['key_sentences'], 1):
                print(f"{i}. {sentence}")
            
            print(f"\n🏷️ Keywords:")
            print(", ".join(result['keywords'][:10]))  # Show first 10 keywords
            
            print(f"\n🏷️ Named Entities:")
            for category, entities in result['entities'].items():
                if entities:
                    print(f"{category}: {', '.join(entities[:5])}")  # Show first 5 entities
            
            # Test question answering
            print(f"\n❓ Testing Question Answering:")
            question = "What is artificial intelligence?"
            qa_result = extractor.answer_question(result['text'], question)
            print(f"Question: {question}")
            print(f"Answer: {qa_result['answer']}")
            print(f"Confidence: {qa_result['confidence']:.2%}")
            
            # Clean up
            os.unlink(test_pdf_path)
            print(f"\n🧹 Cleaned up test file: {test_pdf_path}")
            
        else:
            print("⚠️ Could not create test PDF, testing with text input...")
            test_text = """
            Artificial intelligence (AI) is intelligence demonstrated by machines, in contrast to the natural intelligence displayed by humans and animals.
            Machine learning is a subset of artificial intelligence that focuses on algorithms that can learn from data.
            Deep learning is a subset of machine learning that uses neural networks with multiple layers.
            """
            
            # Test text processing
            summary = extractor.generate_summary(test_text)
            key_sentences = extractor.extract_key_sentences(test_text)
            keywords = extractor.extract_keywords(test_text)
            entities = extractor.extract_entities(test_text)
            
            print(f"📋 Summary: {summary}")
            print(f"🔑 Key Sentences: {key_sentences}")
            print(f"🏷️ Keywords: {keywords}")
            print(f"🏷️ Entities: {entities}")
        
        print("\n✅ All tests completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_pdf_extractor()
    sys.exit(0 if success else 1)