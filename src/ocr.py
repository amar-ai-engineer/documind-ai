"""
OCR module - Extracts text from PDFs and images.
"""

import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io

from src.utils import preprocess_image, bytes_to_image


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extract text from a PDF file.

    Strategy:
    1. Try digital text extraction first (PyMuPDF) - fast and accurate
    2. If that gives us very little text, the PDF is probably scanned
       -> Fall back to OCR on each page
    """
    doc = fitz.open(stream=file_bytes, filetype="pdf")

    # First try: digital text extraction
    all_text = []
    for page in doc:
        text = page.get_text()
        all_text.append(text)

    combined_text = "\n".join(all_text).strip()

    # If we got decent text, we're done
    if len(combined_text) > 50:
        doc.close()
        return combined_text

    # Second try: OCR each page (it's a scanned PDF)
    ocr_text = []
    for page in doc:
        # Convert PDF page to image
        pix = page.get_pixmap(dpi=300)
        img_bytes = pix.tobytes("png")
        image = Image.open(io.BytesIO(img_bytes))

        # Preprocess and OCR
        image = preprocess_image(image)
        text = pytesseract.image_to_string(image)
        ocr_text.append(text)

    doc.close()
    return "\n".join(ocr_text).strip()


def extract_text_from_image(file_bytes: bytes) -> str:
    """
    Extract text from an image file using Tesseract OCR.
    """
    image = bytes_to_image(file_bytes)
    image = preprocess_image(image)
    text = pytesseract.image_to_string(image)
    return text.strip()


def extract_text(file_bytes: bytes, filename: str) -> str:
    """
    Main entry point - figures out file type and extracts text accordingly.

    This is the function the rest of the app calls.
    It hides all the complexity of "is it a PDF or image? digital or scanned?"
    behind a simple interface.
    """
    from src.utils import is_pdf, is_image

    if is_pdf(filename):
        return extract_text_from_pdf(file_bytes)
    elif is_image(filename):
        return extract_text_from_image(file_bytes)
    else:
        raise ValueError(f"Can't process this file type: {filename}")
