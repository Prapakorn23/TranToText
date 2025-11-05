import os
from typing import Optional, Tuple

from extractors.pdf_text_extractor import extract_text_from_pdf_bytes, fix_thai_vowel_spacing
from docx import Document
import chardet


def extract_text_from_upload(filename: str, file_bytes: bytes) -> Tuple[str, bool]:
    """
    Extract text from uploaded file.
    Returns tuple of (extracted_text, is_ocr_used)
    """
    ext = os.path.splitext(filename)[1].lower()
    if ext == ".pdf":
        text, is_ocr = extract_text_from_pdf_bytes(file_bytes)
        return text, is_ocr
    if ext == ".docx":
        return _extract_text_from_docx_bytes(file_bytes), False
    if ext in (".txt", ".log", ".md"):
        return _extract_text_from_plaintext_bytes(file_bytes), False
    if ext in (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff"):
        return _extract_text_from_image_bytes(file_bytes), True
    raise ValueError(f"ไม่รองรับประเภทไฟล์: {ext}")


def _extract_text_from_docx_bytes(file_bytes: bytes) -> str:
    from io import BytesIO
    buf = BytesIO(file_bytes)
    doc = Document(buf)
    paragraphs = [p.text for p in doc.paragraphs]
    return "\n".join(p for p in paragraphs if p is not None)


def _extract_text_from_plaintext_bytes(file_bytes: bytes) -> str:
    # Detect encoding then decode
    detection = chardet.detect(file_bytes)
    encoding = detection.get("encoding") or "utf-8"
    try:
        return file_bytes.decode(encoding, errors="replace")
    except Exception:
        return file_bytes.decode("utf-8", errors="replace")


def _extract_text_from_image_bytes(file_bytes: bytes) -> str:
    """Extract text from image using OCR."""
    try:
        from PIL import Image
        import pytesseract
        from io import BytesIO
        
        # Load image from bytes
        image = Image.open(BytesIO(file_bytes))
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Use pytesseract for OCR
        # Try Thai first, then English
        try:
            text = pytesseract.image_to_string(image, lang='tha+eng')
        except Exception:
            # Fallback to English only
            text = pytesseract.image_to_string(image, lang='eng')
        
        # แก้ไขปัญหาสระ -ำ ที่มีช่องว่างเพิ่ม
        text = fix_thai_vowel_spacing(text.strip())
        
        return text
        
    except ImportError:
        raise ValueError("OCR libraries not installed. Please install: pip install Pillow pytesseract")
    except Exception as e:
        raise ValueError(f"OCR failed: {str(e)}")