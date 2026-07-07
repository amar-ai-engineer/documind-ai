"""
LLM-based entity extraction using Google Gemini (free API).
"""

import json
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()


def _get_model():
    """Set up Gemini model. Fails fast with clear error if no API key."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError(
            "Missing GOOGLE_API_KEY. Get a free one at https://aistudio.google.com/apikey"
        )
    genai.configure(api_key=api_key)
    return genai.GenerativeModel("gemini-2.5-flash")


# Different prompts for different document types.
# This is what makes the extraction accurate - we ask for the RIGHT fields.
EXTRACTION_PROMPTS = {
    "invoice": """Extract the following fields from this invoice text.
Return ONLY valid JSON, no other text.

Fields to extract:
{{
    "vendor_name": "company that sent the invoice",
    "vendor_address": "their address",
    "vendor_email": "their email",
    "vendor_phone": "their phone",
    "customer_name": "who the invoice is for",
    "invoice_number": "invoice ID or number",
    "invoice_date": "when it was issued",
    "due_date": "when payment is due",
    "line_items": [
        {{"description": "item name", "quantity": "qty", "unit_price": "price per unit", "total": "line total"}}
    ],
    "subtotal": "before tax",
    "tax": "tax amount",
    "total": "final amount due",
    "currency": "USD, EUR, etc.",
    "payment_terms": "payment conditions",
    "notes": "any additional notes"
}}

Use "" for any field you can't find. For line_items, return empty list [] if none found.

INVOICE TEXT:
{text}""",

    "receipt": """Extract the following fields from this receipt text.
Return ONLY valid JSON, no other text.

Fields to extract:
{{
    "store_name": "business name",
    "store_address": "store location",
    "store_phone": "store phone",
    "receipt_number": "transaction or receipt ID",
    "date": "purchase date",
    "time": "purchase time",
    "items": [
        {{"name": "item name", "quantity": "qty", "price": "item price"}}
    ],
    "subtotal": "before tax",
    "tax": "tax amount",
    "total": "total paid",
    "payment_method": "cash, card, etc.",
    "currency": "USD, EUR, etc."
}}

Use "" for any field you can't find. For items, return empty list [] if none found.

RECEIPT TEXT:
{text}""",

    "contract": """Extract the following fields from this contract/agreement text.
Return ONLY valid JSON, no other text.

Fields to extract:
{{
    "contract_title": "name or title of the agreement",
    "party_1": "first party name",
    "party_2": "second party name",
    "effective_date": "when the contract starts",
    "end_date": "when it expires",
    "contract_value": "monetary value if mentioned",
    "key_terms": ["list of important terms or clauses"],
    "governing_law": "jurisdiction",
    "signatures": ["names of signers"]
}}

Use "" for any field you can't find. For lists, return empty list [] if none found.

CONTRACT TEXT:
{text}""",

    "other": """Extract all important information from this document text.
Return ONLY valid JSON, no other text.

Fields to extract:
{{
    "document_type": "your best guess of what this document is",
    "key_entities": ["important names, companies, or organizations mentioned"],
    "dates": ["all dates found"],
    "amounts": ["all monetary amounts found"],
    "contact_info": {{"emails": [], "phones": []}},
    "summary": "2-3 sentence summary of the document"
}}

Use "" for any field you can't find. For lists, return empty list [] if none found.

DOCUMENT TEXT:
{text}"""
}


def extract_with_llm(text: str, doc_type: str) -> dict:
    """
    Send document text to Gemini and get structured data back.
    """
    model = _get_model()

    # Pick the right prompt template
    prompt_template = EXTRACTION_PROMPTS.get(doc_type, EXTRACTION_PROMPTS["other"])
    prompt = prompt_template.format(text=text[:4000])  # Limit text to avoid token overflow

    try:
        response = model.generate_content(prompt)
        response_text = response.text.strip()

        # Clean up response - Gemini sometimes wraps JSON in markdown code blocks
        if response_text.startswith("```"):
            # Remove ```json and ``` markers
            lines = response_text.split("\n")
            lines = [l for l in lines if not l.strip().startswith("```")]
            response_text = "\n".join(lines)

        result = json.loads(response_text)
        return {"status": "success", "data": result, "method": "gemini"}

    except json.JSONDecodeError:
        # LLM gave us something that's not valid JSON
        # Return the raw text so user can still see something useful
        return {
            "status": "partial",
            "data": {"raw_response": response_text},
            "method": "gemini",
            "note": "Could not parse as JSON. Showing raw response."
        }
    except Exception as e:
        return {
            "status": "error",
            "data": {},
            "method": "gemini",
            "error": str(e)
        }
