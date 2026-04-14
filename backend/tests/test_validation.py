from app.services.validation_service import standardize_record, validate_record


def test_standardize_and_validate_valid_record():
    record = {
        "sample_code": " s-1 ",
        "sample_type": "blood",
        "source": "clinic a",
        "collection_date": "2025-04-08",
        "value": "12.3",
        "unit": "MG",
    }
    standardized = standardize_record(record)
    errors = validate_record(standardized)

    assert standardized["sample_code"] == "S-1"
    assert standardized["sample_type"] == "Blood"
    assert standardized["source"] == "Clinic A"
    assert standardized["value"] == 12.3
    assert standardized["unit"] == "mg"
    assert errors == []
