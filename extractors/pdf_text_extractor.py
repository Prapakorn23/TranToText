import fitz  # PyMuPDF
from typing import List, Tuple
import pytesseract
from pdf2image import convert_from_bytes
from PIL import Image
import io


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> Tuple[str, bool]:
    """Extract text from a PDF given as bytes using PyMuPDF.
    
    This function first tries to extract text directly. If no text is found,
    it converts pages to images and uses OCR to extract text.
    
    Returns tuple of (extracted_text, is_ocr_used)
    """
    text_chunks: List[str] = []
    ocr_used = False
    
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        for page_index in range(doc.page_count):
            page = doc.load_page(page_index)
            page_text = page.get_text("text").strip()
            
            # If no text found, use OCR
            if not page_text:
                page_text = extract_text_with_ocr(pdf_bytes, page_index)
                if page_text:
                    ocr_used = True
            
            text_chunks.append(page_text)
    
    # Join pages with clear separator
    return "\n\n----- PAGE BREAK -----\n\n".join(chunk for chunk in text_chunks if chunk), ocr_used


def extract_text_with_ocr(pdf_bytes: bytes, page_index: int) -> str:
    """Extract text from a specific page using OCR."""
    try:
        # Convert PDF page to image
        images = convert_from_bytes(pdf_bytes, first_page=page_index + 1, last_page=page_index + 1)
        if not images:
            return ""
        
        # Extract text using Tesseract OCR
        # Try Thai first, then English if Thai fails
        try:
            text = pytesseract.image_to_string(images[0], lang='tha+eng')
        except:
            # Fallback to English only
            text = pytesseract.image_to_string(images[0], lang='eng')
        
        return text.strip()
    except Exception as e:
        print(f"OCR error on page {page_index}: {e}")
        return ""


