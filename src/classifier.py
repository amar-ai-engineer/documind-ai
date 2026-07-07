"""
Document type classifier - Figures out what kind of document we're looking at.
"""


# Keywords that strongly suggest a document type
DOCUMENT_PATTERNS = {
    "invoice": [
        "invoice", "inv", "bill to", "ship to", "invoice number",
        "invoice date", "due date", "payment terms", "subtotal",
        "tax", "total due", "amount due", "purchase order",
        "qty", "quantity", "unit price", "description",
        "remit to", "net amount"
    ],
    "receipt": [
        "receipt", "transaction", "paid", "payment received",
        "change", "cash", "credit card", "debit card",
        "thank you", "store", "cashier", "register",
        "subtotal", "total", "visa", "mastercard",
        "order #", "served by"
    ],
    "contract": [
        "agreement", "contract", "hereby", "whereas",
        "party", "parties", "terms and conditions",
        "effective date", "termination", "obligation",
        "signature", "witness", "governing law",
        "confidential", "liability", "indemnify"
    ],
}


def classify_document(text: str) -> dict:
    """
    Classify a document based on keyword matching.

    Returns:
        dict with 'doc_type' and 'confidence' (rough score)
    """
    text_lower = text.lower()
    scores = {}

    for doc_type, keywords in DOCUMENT_PATTERNS.items():
        matches = sum(1 for kw in keywords if kw in text_lower)
        scores[doc_type] = matches

    if not scores or max(scores.values()) == 0:
        return {"doc_type": "other", "confidence": 0.0}

    best_type = max(scores, key=scores.get)
    best_score = scores[best_type]
    total_keywords = len(DOCUMENT_PATTERNS[best_type])

    # Rough confidence: what percentage of keywords matched
    confidence = round(min(best_score / max(total_keywords * 0.3, 1), 1.0), 2)

    # If very few keywords matched, call it "other"
    if best_score < 2:
        return {"doc_type": "other", "confidence": 0.0}

    return {"doc_type": best_type, "confidence": confidence}
