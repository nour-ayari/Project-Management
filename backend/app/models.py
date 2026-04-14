from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlmodel import SQLModel, Field


class Sample(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    sample_code: str = Field(index=True)
    sample_type: str
    source: str
    collection_date: Optional[datetime] = None
    value: Optional[float] = None
    unit: Optional[str] = None
    raw_payload: str = "{}"
    validation_errors: str = "[]"
    status: str = Field(default="pending")
    rejection_comment: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
