import os
from typing import Optional

from extractors.pdf_text_extractor import extract_text_from_pdf_bytes
from docx import Document
import chardet


def extract_text_from_upload(filename: str, file_bytes: bytes) -> str:
    ext = os.path.splitext(filename)[1].lower()
    if ext == ".pdf":
        return extract_text_from_pdf_bytes(file_bytes)
    if ext == ".docx":
        return _extract_text_from_docx_bytes(file_bytes)
    if ext in (".txt", ".log", ".md"):
        return _extract_text_from_plaintext_bytes(file_bytes)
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
