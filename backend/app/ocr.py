"""Reads readings from a photo of a gauge or a part label. Needs Tesseract installed
on the machine plus the optional pytesseract and pillow packages."""
import io
import re

PATTERNS = {
    "coolant_temp_c": r"(?:coolant|temp(?:erature)?)\D{0,15}(\d{2,3}(?:\.\d)?)",
    "oil_pressure_kpa": r"oil\s*(?:press(?:ure)?)?\D{0,15}(\d{2,3}(?:\.\d)?)",
    "battery_voltage": r"(?:battery|batt|volt(?:age)?)\D{0,15}(\d{1,2}\.\d{1,2})",
    "tyre_pressure_psi": r"(?:tyre|tire|psi)\D{0,15}(\d{1,2}(?:\.\d)?)",
    "brake_fluid_pct": r"brake\s*fluid\D{0,15}(\d{1,3})",
    "fuel_pct": r"fuel\D{0,15}(\d{1,3})",
}


def extract_text(image_bytes: bytes) -> str:
    try:
        import pytesseract
        from PIL import Image
    except ImportError:
        raise RuntimeError("OCR is not installed. Install pytesseract and pillow, and Tesseract itself.")
    img = Image.open(io.BytesIO(image_bytes))
    return pytesseract.image_to_string(img)


def readings_from_text(text: str) -> dict:
    found = {}
    lowered = text.lower()
    for key, pattern in PATTERNS.items():
        m = re.search(pattern, lowered)
        if m:
            found[key] = float(m.group(1))
    return found
