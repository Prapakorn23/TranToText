import fitz  # PyMuPDF
from typing import List, Tuple
import pytesseract
from pdf2image import convert_from_bytes
from PIL import Image
import io
import re

def fix_thai_vowel_spacing(text: str) -> str:
    """
    แก้ไขปัญหาการแยกสระ -ำ ที่มีช่องว่างเพิ่ม
    เช่น "จ านวน" -> "จำนวน"
    """
    # แก้ไขกรณีเฉพาะของคำ "จำนวน" ที่มักพบปัญหา
    # "จ า น ว น" -> "จำนวน"
    text = re.sub(r'จ\s+า\s+น\s+ว\s+น', 'จำนวน', text)
    text = re.sub(r'จ\s+า\s+น\s+ว\s+น\s+ร', 'จำนวนร', text)
    
    # แก้ไขกรณี "จ านวน" -> "จำนวน" (ไม่มีช่องว่างระหว่างพยัญชนะอื่นๆ)
    text = re.sub(r'จ\s+า\s*น\s*ว\s*น', 'จำนวน', text)
    text = re.sub(r'จ\s+า\s*น\s*ว\s*น\s*ร', 'จำนวนร', text)
    
    # แก้ไขกรณีทั่วไป: [พยัญชนะ] [า] [พยัญชนะ] -> [พยัญชนะ][ำ][พยัญชนะ]
    # เช่น "ข าว" -> "ข้าว", "ป าน" -> "ป่าน"
    text = re.sub(r'([ก-๙])\s+า\s+([ก-๙])', r'\1ำ\2', text)
    
    # แก้ไขกรณีที่มีพยัญชนะมากกว่า 1 ตัวหลังสระ า
    text = re.sub(r'([ก-๙])\s+า\s*([ก-๙])\s*([ก-๙])', r'\1ำ\2\3', text)
    
    # แก้ไขกรณีที่มีพยัญชนะมากกว่า 2 ตัวหลังสระ า
    text = re.sub(r'([ก-๙])\s+า\s*([ก-๙])\s*([ก-๙])\s*([ก-๙])', r'\1ำ\2\3\4', text)
    
    # แก้ไขกรณีที่มีพยัญชนะมากกว่า 3 ตัวหลังสระ า
    text = re.sub(r'([ก-๙])\s+า\s*([ก-๙])\s*([ก-๙])\s*([ก-๙])\s*([ก-๙])', r'\1ำ\2\3\4\5', text)
    
    # แก้ไขช่องว่างหลายช่องให้เป็นช่องว่างเดียว
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()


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
    
    # Join pages without separator
    full_text = "\n\n".join(chunk for chunk in text_chunks if chunk)
    
    # แก้ไขปัญหาสระ -ำ ที่มีช่องว่างเพิ่ม
    full_text = fix_thai_vowel_spacing(full_text)
    
    return full_text, ocr_used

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
        
        # แก้ไขปัญหาสระ -ำ ที่มีช่องว่างเพิ่ม
        text = fix_thai_vowel_spacing(text.strip())
        
        return text
    except Exception as e:
        print(f"OCR error on page {page_index}: {e}")
        return ""