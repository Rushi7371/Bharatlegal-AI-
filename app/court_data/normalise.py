"""Deterministic normalisation for approved court-source records.

Normalisation preserves source values and provenance. It does not infer missing
case facts, merge identities across sources, or decide whether a record is public.
"""
from __future__ import annotations

import hashlib
import re
from typing import Any

from .provenance import canonical_json_hash


def _required_text(record: dict[str, Any], key: str) -> str:
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be a non-empty string.")
    return value.strip()


def _optional_text(record: dict[str, Any], key: str) -> str | None:
    value = record.get(key)
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        raise ValueError(f"{key} must be a string when provided.")
    return value.strip() or None


def _list_of_objects(record: dict[str, Any], key: str) -> list[dict[str, Any]]:
    value = record.get(key, [])
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(item, dict) for item in value):
        raise ValueError(f"{key} must be a list of objects.")
    # Copy to avoid mutating connector-owned payloads.
    return [dict(item) for item in value]


def _stable_id(kind: str, source_id: str, source_record_id: str) -> str:
    raw = f"{kind}:{source_id}:{source_record_id}"
    return f"{kind}_{hashlib.sha256(raw.encode('utf-8')).hexdigest()[:32]}"


def normalise_case(record: dict[str, Any], source: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict) or not isinstance(source, dict):
        raise TypeError("record and source must be dictionaries.")
    source_id = _required_text(source, "source_id")
    source_record_id = _required_text(source, "source_record_id")
    court_name = _optional_text(record, "court_name")
    jurisdiction = _optional_text(record, "jurisdiction")
    if not court_name or not jurisdiction:
        raise ValueError("court_name and jurisdiction are required; values are not inferred.")
    case_year = record.get("case_year")
    if case_year is not None and (not isinstance(case_year, int) or isinstance(case_year, bool)):
        raise ValueError("case_year must be an integer when provided.")
    case_number = _optional_text(record, "case_number")
    cnr = _optional_text(record, "cnr")
    return {
        "canonical_id": _stable_id("case", source_id, source_record_id),
        "jurisdiction": jurisdiction,
        "court_name": court_name,
        "case_number": case_number,
        "case_number_normalised": re.sub(r"\\s+", " ", case_number).casefold() if case_number else None,
        "case_year": case_year,
        "cnr": cnr,
        "case_type": _optional_text(record, "case_type"),
        "status": _optional_text(record, "status"),
        "filing_date": _optional_text(record, "filing_date"),
        "parties": _list_of_objects(record, "parties"),
        "advocates": _list_of_objects(record, "advocates"),
        "source": dict(source),
        "record_sha256": canonical_json_hash(record),
    }


def normalise_document(record: dict[str, Any], source: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict) or not isinstance(source, dict):
        raise TypeError("record and source must be dictionaries.")
    source_id = _required_text(source, "source_id")
    source_record_id = _required_text(source, "source_record_id")
    document_type = _required_text(record, "document_type").casefold()
    content = _optional_text(record, "text")
    return {
        "canonical_id": _stable_id("doc", source_id, source_record_id),
        "document_type": document_type,
        "title": _optional_text(record, "title"),
        "document_url": _optional_text(record, "document_url") or _optional_text(record, "source_url"),
        "text": content,
        "language": _optional_text(record, "language"),
        "extraction_status": "complete" if content else "pending",
        "content_sha256": hashlib.sha256(content.encode("utf-8")).hexdigest()
            if content else canonical_json_hash(record),
        "source": dict(source),
    }
