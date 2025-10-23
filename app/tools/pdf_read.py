# app/tools/pdf_read.py
# Minimal PDF text extraction + field parsers for Sprintax summary + W-2
import io, re
import pdfplumber

# OCR is optional (for scanned PDFs). If tesseract isn't installed, we just skip it.
try:
    import pytesseract
    from PIL import Image
    OCR_AVAILABLE = True
except Exception:
    OCR_AVAILABLE = False


def _pdf_to_text_fallback_ocr(file_bytes: bytes) -> str:
    """Rasterize pages and OCR them if no text layer is present."""
    if not OCR_AVAILABLE:
        return ""
    try:
        text_blocks = []
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                # Render page to image and OCR
                im = page.to_image(resolution=200).original
                text_blocks.append(pytesseract.image_to_string(im))
        return "\n".join(text_blocks)
    except Exception:
        return ""


def pdf_to_text(file_bytes: bytes) -> str:
    """Extract text from a digital PDF; fall back to OCR if empty."""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            pages_text = []
            for p in pdf.pages:
                t = p.extract_text() or ""
                pages_text.append(t)
        text = "\n".join(pages_text).strip()
        if text:
            return text
    except Exception:
        pass
    # Fallback to OCR if no text layer
    return _pdf_to_text_fallback_ocr(file_bytes)


# ---------- Simple regex patterns tailored to our MVP ----------
SPRINTAX_PATTERNS = {
    "country": r"(Country of residence.*?:\s*)(?P<val>[A-Za-z ]+)",
    "visa": r"(Visa type:\s*)(?P<val>[A-Z0-9\-]+)",
    "entry_year": r"(First entry to U\.S\.\:\s*)(?P<val>\d{4})",
    "declared_residency": r"(Declared residency status.*?:\s*)(?P<val>nonresident|resident)",
}

W2_PATTERNS = {
    "w2_box1": r"(Box\s*1.*?:\s*)(?P<val>\d{1,3}(?:,\d{3})*(?:\.\d{2})?)",
    "fica_ss": r"(Social Security tax withheld.*?:\s*)(?P<val>\d{1,3}(?:,\d{3})*(?:\.\d{2})?)",
    "fica_medicare": r"(Medicare tax withheld.*?:\s*)(?P<val>\d{1,3}(?:,\d{3})*(?:\.\d{2})?)",
}


def _first_match(text: str, pattern: str):
    m = re.search(pattern, text, flags=re.IGNORECASE)
    return m.group("val").strip() if m else None


def parse_sprintax_summary(file_bytes: bytes) -> dict:
    """Return dict of fields we care about from a Sprintax-like summary PDF."""
    txt = pdf_to_text(file_bytes)
    out = {}
    out["country"] = _first_match(txt, SPRINTAX_PATTERNS["country"])
    out["visa"] = _first_match(txt, SPRINTAX_PATTERNS["visa"])
    ey = _first_match(txt, SPRINTAX_PATTERNS["entry_year"])
    out["entry_year"] = int(ey) if ey and ey.isdigit() else None
    dr = _first_match(txt, SPRINTAX_PATTERNS["declared_residency"])
    out["declared_residency"] = dr.lower() if dr else None
    return out


def _to_float(s: str | None):
    if s is None:
        return None
    return float(s.replace(",", ""))


def parse_w2(file_bytes: bytes) -> dict:
    """Return dict of W-2 amounts (Box 1, FICA SS, FICA Medicare)."""
    txt = pdf_to_text(file_bytes)
    out = {}
    out["w2_box1"] = _to_float(_first_match(txt, W2_PATTERNS["w2_box1"]))
    out["fica_ss"] = _to_float(_first_match(txt, W2_PATTERNS["fica_ss"]))
    out["fica_medicare"] = _to_float(_first_match(txt, W2_PATTERNS["fica_medicare"]))
    return out
