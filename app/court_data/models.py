"""Canonical court data models."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

def utc_now(): return datetime.now(timezone.utc)

@dataclass(frozen=True)
class SourceRecord:
    source_id: str
    source_url: str
    source_record_id: str
    retrieved_at: datetime
    reuse_permission: str
    restriction_status: str = "unknown"

@dataclass
class CourtCase:
    canonical_id: str
    jurisdiction: str
    court_name: str
    case_number: str | None = None
    case_year: int | None = None
    cnr: str | None = None
    case_type: str | None = None
    status: str | None = None
    filing_date: str | None = None
    parties: list[dict[str, Any]] = field(default_factory=list)
    advocates: list[dict[str, Any]] = field(default_factory=list)
    source: SourceRecord | None = None

@dataclass
class CourtDocument:
    canonical_id: str
    document_type: str
    title: str | None
    source: SourceRecord
    content_sha256: str
    document_url: str | None = None
    text: str | None = None
    language: str | None = None
    extraction_status: str = "pending"
