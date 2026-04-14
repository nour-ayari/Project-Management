from __future__ import annotations

import json
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlmodel import Session

from app.database import get_session
from app.models import Sample
from app.schemas import SampleRead, UploadSummary
from app.services.notification_service import notify_pending_validation
from app.services.parser_service import parse_uploaded_file
from app.services.validation_service import standardize_record, validate_record

router = APIRouter(tags=["upload"])


@router.post("/", response_model=UploadSummary)
def upload_samples(
    file: Annotated[UploadFile, File(...)],
    session: Session = Depends(get_session),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")

    content = file.file.read()
    if not content:
        raise HTTPException(status_code=400, detail="File is empty")

    try:
        records = parse_uploaded_file(file.filename, content)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    imported = 0
    failed = 0
    errors: list[str] = []
    sample_reads: list[SampleRead] = []

    for idx, raw_record in enumerate(records, start=1):
        try:
            standardized = standardize_record(raw_record)
            validation_errors = validate_record(standardized)

            sample = Sample(
                sample_code=standardized.get("sample_code") or f"AUTO-{idx}",
                sample_type=standardized.get("sample_type") or "Unknown",
                source=standardized.get("source") or "Unknown",
                collection_date=standardized.get("collection_date"),
                value=standardized.get("value"),
                unit=standardized.get("unit"),
                raw_payload=json.dumps(raw_record, default=str),
                validation_errors=json.dumps(validation_errors),
                status="pending",
            )
            session.add(sample)
            session.commit()
            session.refresh(sample)
            notify_pending_validation(sample.sample_code)
            imported += 1
            sample_reads.append(
                SampleRead(
                    id=sample.id,
                    sample_code=sample.sample_code,
                    sample_type=sample.sample_type,
                    source=sample.source,
                    collection_date=sample.collection_date,
                    value=sample.value,
                    unit=sample.unit,
                    status=sample.status,
                    rejection_comment=sample.rejection_comment,
                    validation_errors=validation_errors,
                    created_at=sample.created_at,
                    updated_at=sample.updated_at,
                )
            )
        except Exception as exc:
            failed += 1
            errors.append(f"Row {idx}: {exc}")

    return UploadSummary(imported=imported, failed=failed, errors=errors, samples=sample_reads)
