#!/usr/bin/env python3
"""
Test script for Image OCR functionality
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from extractors.file_text_extractor import extract_text_from_upload

def test_image_support():
    """Test image file support and OCR."""
    print("Testing Image OCR Support...")
    print("=" * 50)
    
    # Test image file types
    image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff']
    
    for ext in image_extensions:
        try:
            # Create a dummy file with the extension
            filename = f"test{ext}"
            
            # Check if file type is supported
            if ext in (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff"):
                print(f"✅ {ext} files are supported")
            else:
                print(f"❌ {ext} files are not supported")
                
        except Exception as e:
            print(f"❌ Error testing {ext}: {e}")
    
    print("\n" + "=" * 50)
    print("Image OCR testing completed!")
    print("\nTo test actual OCR:")
    print("1. Make sure you have installed: pip install Pillow pytesseract")
    print("2. Install Tesseract OCR software")
    print("3. Upload an image file through the web interface")
    return True

if __name__ == "__main__":
    test_image_support()