"""
Regex fallback parser - Extracts common fields without using any API.
"""

import re
from typing import Optional


def extract_dates(text: str) -> list[str]:
    """Find dates in common formats."""
    patterns = [
        r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',        # 12/31/2024 or 12-31-2024
        r'\d{4}[/-]\d{1,2}[/-]\d{1,2}',            # 2024-12-31
        r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2},?\s+\d{4}',  # March 5, 2026
        r'\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}',     # 5 March 2026
    ]
    dates = []
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        dates.extend(matches)
    return dates


def extract_amounts(text: str) -> list[str]:
    """Find money amounts like $1,234.56 or 1234.56 USD."""
    patterns = [
        r'[\$\£\€]\s?\d{1,3}(?:,\d{3})*(?:\.\d{2})?',  # $1,234.56
        r'\d{1,3}(?:,\d{3})*\.\d{2}\s?(?:USD|EUR|GBP|PKR)',  # 1234.56 USD
        r'(?:total|amount|due|paid|subtotal|tax)[:\s]*[\$\£\€]?\s?\d{1,3}(?:,\d{3})*(?:\.\d{2})?',  # Total: $500.00
    ]
    amounts = []
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        amounts.extend(matches)
    return amounts


def extract_emails(text: str) -> list[str]:
    """Find email addresses."""
    pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    return re.findall(pattern, text)


def extract_phone_numbers(text: str) -> list[str]:
    """Find phone numbers in common formats."""
    patterns = [
        r'(?:\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # (123) 456-7890
        r'\+\d{1,3}[-.\s]\d{3,4}[-.\s]\d{3,4}[-.\s]?\d{0,4}',          # +92-300-1234567
    ]
    phones = []
    for pattern in patterns:
        matches = re.findall(pattern, text)
        phones.extend(matches)
    return phones


def extract_invoice_number(text: str) -> Optional[str]:
    """Find invoice/receipt number."""
    patterns = [
        r'(?:invoice|inv|receipt|order|ref|reference)\s*(?:#|no\.?|number)?\s*[:\s]*([A-Z0-9-]+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return None


def extract_with_regex(text: str) -> dict:
    """
    Run all regex extractors and return whatever we find.

    This gives us a "best effort" extraction without any API calls.
    The LLM extractor will do a better job, but this is our safety net.
    """
    return {
        "dates_found": extract_dates(text),
        "amounts_found": extract_amounts(text),
        "emails_found": extract_emails(text),
        "phones_found": extract_phone_numbers(text),
        "reference_number": extract_invoice_number(text),
    }
