"""Local-heuristic document intelligence.

No cloud key is needed: classification, field extraction and summarisation
run on deterministic rules/regex. If OPENAI_API_KEY is set, callers may
optionally pass text to an LLM summariser — this module never calls it.
"""
import re
from dataclasses import dataclass

RULES = {
    "Invoice": ["invoice", "total due", "amount due", "tax id", "bill to", "payment due"],
    "ID Card": ["national id", "nid", "date of birth", "passport", "id no"],
    "Certificate": ["certificate", "awarded", "university", "bachelor", "this is to certify"],
    "Receipt": ["receipt", "paid", "cashier", "thank you for shopping"],
    "Contract": ["agreement", "hereby agree", "party a", "terms and conditions"],
}

FIELD_PATTERNS = {
    "amount": r"(?:total(?:\s+due)?|amount due|grand total)\s*[:\-]?\s*(?:BDT|Tk|\$)?\s*([\d,]+\.\d{2}|[\d,]+)",
    "date": r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})",
    "email": r"[\w.+-]+@[\w-]+\.[\w.]+",
    "invoice_no": r"(?:invoice\s*(?:no|#|number))\s*[:\-]?\s*([A-Za-z0-9\-/]+)",
    "phone": r"(\+?8801[3-9]\d{8}|01[3-9]\d{8})",
}

@dataclass
class ScanResult:
    doc_type: str
    confidence: float
    fields: dict
    summary: str
    word_count: int

def classify(text: str) -> tuple[str, float]:
    low = text.lower()
    best, best_score = "Other", 0
    for doc_type, keywords in RULES.items():
        score = sum(1 for k in keywords if k in low)
        if score > best_score:
            best, best_score = doc_type, score
    confidence = round(min(0.95, 0.55 + 0.12 * best_score), 2) if best_score else 0.40
    return best, confidence

def extract_fields(text: str) -> dict:
    out = {}
    for k, pat in FIELD_PATTERNS.items():
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            out[k] = m.group(1) if m.lastindex else m.group(0)
    return out

def summarise(text: str, max_sentences: int = 2) -> str:
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    return " ".join(sents[:max_sentences]) or "No readable text found."

def extract_text_from_bytes(data: bytes, filename: str) -> str:
    """Best-effort text extraction. PDF via PyMuPDF if installed, else UTF-8 decode."""
    if filename.lower().endswith(".pdf"):
        try:
            import fitz  # PyMuPDF, optional
            doc = fitz.open(stream=data, filetype="pdf")
            return "\n".join(p.get_text() for p in doc)
        except Exception:
            pass
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("utf-8", errors="ignore")

def scan_text(text: str) -> ScanResult:
    doc_type, conf = classify(text)
    return ScanResult(doc_type, conf, extract_fields(text),
                       summarise(text), len(text.split()))
