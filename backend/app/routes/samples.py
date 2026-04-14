from __future__ import annotations

import json
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.database import get_session
from app.models import Sample
from app.schemas import SampleRead, SampleStatusUpdate

router = APIRouter(tags=["samples"])


@router.get("/", response_model=list[SampleRead])
def list_samples(session: Session = Depends(get_session)):
    samples = session.exec(select(Sample).order_by(Sample.created_at.desc())).all()
    return [
        SampleRead(
            id=s.id,
            sample_code=s.sample_code,
            sample_type=s.sample_type,
            source=s.source,
            collection_date=s.collection_date,
            value=s.value,
            unit=s.unit,
            status=s.status,
            rejection_comment=s.rejection_comment,
            validation_errors=json.loads(s.validation_errors),
            created_at=s.created_at,
            updated_at=s.updated_at,
        )
        for s in samples
    ]


@router.patch("/{sample_id}/status", response_model=SampleRead)
def update_sample_status(
    sample_id: int,
    payload: SampleStatusUpdate,
    session: Session = Depends(get_session),
):
    sample = session.get(Sample, sample_id)
    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")

    sample.status = payload.status
    sample.rejection_comment = payload.comment
    sample.updated_at = datetime.utcnow()
    session.add(sample)
    session.commit()
    session.refresh(sample)

    return SampleRead(
        id=sample.id,
        sample_code=sample.sample_code,
        sample_type=sample.sample_type,
        source=sample.source,
        collection_date=sample.collection_date,
        value=sample.value,
        unit=sample.unit,
        status=sample.status,
        rejection_comment=sample.rejection_comment,
        validation_errors=json.loads(sample.validation_errors),
        created_at=sample.created_at,
        updated_at=sample.updated_at,
    )


@router.delete("/{sample_id}")
def delete_sample(
    sample_id: int,
    session: Session = Depends(get_session),
):
    sample = session.get(Sample, sample_id)
    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")

    session.delete(sample)
    session.commit()

    return {"message": f"Sample {sample_id} deleted successfully"}