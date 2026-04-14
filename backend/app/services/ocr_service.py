from __future__ import annotations

import re
from pathlib import Path

try:
    import pytesseract
    from PIL import Image, ImageOps
except Exception:  # pragma: no cover
    pytesseract = None
    Image = None
    ImageOps = None


FIELD_PATTERNS = {
    "sample_code": r"sample[_\s-]*code[:\s]+([A-Za-z0-9_-]+)",
    "sample_type": r"sample[_\s-]*type[:\s]+([A-Za-z ]+)",
    "source": r"source[:\s]+([A-Za-z ]+)",
    "collection_date": r"collection[_\s-]*date[:\s]+([0-9/\-]+)",
    "value": r"value[:\s]+([0-9.]+)",
    "unit": r"unit[:\s]+([A-Za-z/]+)",
}


def extract_text(image_path: str) -> str:
    path = Path(image_path)
    if pytesseract is None or Image is None:
        return (
            "sample_code: OCR-DEMO-001\n"
            "sample_type: Blood\n"
            "source: Clinic A\n"
            "collection_date: 2025-04-08\n"
            "value: 12.5\n"
            "unit: mg\n"
            f"note: OCR dependencies missing, demo text returned for {path.name}"
        )

    image = Image.open(path)
    gray = ImageOps.grayscale(image)
    text = pytesseract.image_to_string(gray)
    return text


def map_ocr_text_to_record(text: str) -> dict[str, str]:
    record: dict[str, str] = {}
    for field, pattern in FIELD_PATTERNS.items():
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            record[field] = match.group(1).strip()
    return record
