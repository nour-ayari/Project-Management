from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class SampleStatusUpdate(BaseModel):
    status: str = Field(pattern="^(approved|rejected)$")
    comment: Optional[str] = None


class SampleRead(BaseModel):
    id: int
    sample_code: str
    sample_type: str
    source: str
    collection_date: Optional[datetime] = None
    value: Optional[float] = None
    unit: Optional[str] = None
    status: str
    rejection_comment: Optional[str] = None
    validation_errors: list[str]
    created_at: datetime
    updated_at: datetime


class UploadSummary(BaseModel):
    imported: int
    failed: int
    errors: list[str]
    samples: list[SampleRead]
