from __future__ import annotations

from datetime import datetime
from typing import Any

REQUIRED_FIELDS = ["sample_code", "sample_type", "source"]
ALLOWED_UNITS = {"mg", "g", "ml", "l", "cells/ml", "cfu/ml", "ng/ul", ""}


def _parse_date(value: Any):
    if value in (None, "", "nan"):
        return None
    if isinstance(value, datetime):
        return value
    candidates = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%Y/%m/%d",
        "%d-%m-%Y",
    ]
    for fmt in candidates:
        try:
            return datetime.strptime(str(value).strip(), fmt)
        except ValueError:
            continue
    raise ValueError(f"Unsupported date format: {value}")


def standardize_record(record: dict[str, Any]) -> dict[str, Any]:
    data = {str(k).strip().lower(): v for k, v in record.items()}
    standardized = {
        "sample_code": str(data.get("sample_code", "")).strip().upper(),
        "sample_type": str(data.get("sample_type", "")).strip().title(),
        "source": str(data.get("source", "")).strip().title(),
        "collection_date": None,
        "value": None,
        "unit": str(data.get("unit", "")).strip().lower(),
    }

    if data.get("collection_date") not in (None, ""):
        standardized["collection_date"] = _parse_date(data.get("collection_date"))

    if data.get("value") not in (None, ""):
        standardized["value"] = float(data.get("value"))

    return standardized


def validate_record(record: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    for field in REQUIRED_FIELDS:
        if not record.get(field):
            errors.append(f"Missing required field: {field}")

    if record.get("value") is not None and record["value"] < 0:
        errors.append("Value must be greater than or equal to 0")

    if record.get("unit", "") not in ALLOWED_UNITS:
        errors.append(f"Unsupported unit: {record.get('unit')}")

    return errors
