"""
Utility functions for file handling and image preprocessing.
"""

import os
from PIL import Image
import io


SUPPORTED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"}


def get_file_extension(filename: str) -> str:
    """Get lowercase file extension from filename."""
    return os.path.splitext(filename)[1].lower()


def is_supported_file(filename: str) -> bool:
    """Check if the file type is something we can process."""
    return get_file_extension(filename) in SUPPORTED_EXTENSIONS


def is_pdf(filename: str) -> bool:
    """Check if file is a PDF."""
    return get_file_extension(filename) == ".pdf"


def is_image(filename: str) -> bool:
    """Check if file is an image we can OCR."""
    image_exts = {".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"}
    return get_file_extension(filename) in image_exts


def preprocess_image(image: Image.Image) -> Image.Image:
    """
    Clean up an image before running OCR on it.
    """
    # Convert to grayscale
    if image.mode != "L":
        image = image.convert("L")

    # If image is small, scale it up (Tesseract needs decent resolution)
    width, height = image.size
    if width < 1000:
        scale = 1000 / width
        new_size = (int(width * scale), int(height * scale))
        image = image.resize(new_size, Image.LANCZOS)

    return image


def bytes_to_image(file_bytes: bytes) -> Image.Image:
    """Convert raw file bytes to a PIL Image."""
    return Image.open(io.BytesIO(file_bytes))
