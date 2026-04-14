from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Any
from zipfile import ZipFile
import xml.etree.ElementTree as ET

import pandas as pd

from app.services.ocr_service import extract_text, map_ocr_text_to_record

SUPPORTED_TABULAR = {".csv", ".xlsx", ".xls"}
SUPPORTED_TEXT_DOCS = {".docx"}
SUPPORTED_IMAGES = {".png", ".jpg", ".jpeg", ".tiff", ".bmp"}


def _parse_docx(content: bytes) -> list[dict[str, Any]]:
    with ZipFile(BytesIO(content)) as zf:
        xml = zf.read("word/document.xml")
    root = ET.fromstring(xml)
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paragraphs = []
    for paragraph in root.findall(".//w:p", ns):
        texts = [node.text for node in paragraph.findall(".//w:t", ns) if node.text]
        if texts:
            paragraphs.append("".join(texts))

    pairs: dict[str, str] = {}
    for line in paragraphs:
        if ":" in line:
            key, value = line.split(":", 1)
            pairs[key.strip().lower()] = value.strip()

    if not pairs:
        return []
    return [pairs]


def parse_uploaded_file(filename: str, content: bytes) -> list[dict[str, Any]]:
    suffix = Path(filename).suffix.lower()

    if suffix == ".csv":
        df = pd.read_csv(BytesIO(content))
        return df.fillna("").to_dict(orient="records")

    if suffix in {".xlsx", ".xls"}:
        df = pd.read_excel(BytesIO(content))
        return df.fillna("").to_dict(orient="records")

    if suffix == ".docx":
        return _parse_docx(content)

    if suffix in SUPPORTED_IMAGES:
        temp_path = Path("/tmp") / filename
        temp_path.write_bytes(content)
        text = extract_text(str(temp_path))
        record = map_ocr_text_to_record(text)
        return [record] if record else []

    raise ValueError(f"Unsupported file type: {suffix}")
