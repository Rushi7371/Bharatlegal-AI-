"""PostgreSQL persistence adapter for approved, normalised court records.

The adapter accepts an injected DB-API connection factory so PostgreSQL drivers
remain optional until the deployment environment is deliberately configured.
"""
from __future__ import annotations

import json
from datetime import date
from urllib.parse import urlparse
from typing import Any, Callable

from .provenance import assert_ingestion_allowed


class PostgresCourtDataRepository:
    def __init__(self, connection_factory: Callable[[], Any]):
        if not callable(connection_factory):
            raise TypeError("connection_factory must be callable.")
        self._connection_factory = connection_factory

    def save_case(self, case: dict[str, Any], *, source_catalog: dict[str, Any]) -> str:
        source = case.get("source")
        if not isinstance(source, dict):
            raise ValueError("Case source provenance is required.")
        assert_ingestion_allowed(source)
        self._validate_source_catalog(source_catalog, source)
        conn = self._connection_factory()
        try:
            with conn.cursor() as cur:
                self._assert_current_source_approved(cur, source["source_id"])
                cur.execute(
                    """INSERT INTO court_cases
                    (canonical_id, jurisdiction, court_name, case_number, case_number_normalised, case_year, cnr,
                     case_type, status, filing_date, source_id, source_record_id, source_url,
                     retrieved_at, last_verified_at, record_sha256, parties, advocates)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s::jsonb)
                    ON CONFLICT (source_id, source_record_id) DO UPDATE SET
                    jurisdiction=EXCLUDED.jurisdiction, court_name=EXCLUDED.court_name,
                    case_number=EXCLUDED.case_number, case_number_normalised=EXCLUDED.case_number_normalised,
                    case_year=EXCLUDED.case_year,
                    cnr=EXCLUDED.cnr, case_type=EXCLUDED.case_type, status=EXCLUDED.status,
                    filing_date=EXCLUDED.filing_date, source_url=EXCLUDED.source_url,
                    retrieved_at=EXCLUDED.retrieved_at, last_verified_at=EXCLUDED.last_verified_at,
                    record_sha256=EXCLUDED.record_sha256,
                    parties=EXCLUDED.parties, advocates=EXCLUDED.advocates,
                    updated_at=NOW()""",
                    (
                        case["canonical_id"], case["jurisdiction"], case["court_name"],
                        case.get("case_number"), case.get("case_number_normalised"), case.get("case_year"), case.get("cnr"),
                        case.get("case_type"), case.get("status"), case.get("filing_date"),
                        source["source_id"], source["source_record_id"], source["source_url"],
                        source["retrieved_at"], source["retrieved_at"], case["record_sha256"],
                        json.dumps(case.get("parties", []), ensure_ascii=False),
                        json.dumps(case.get("advocates", []), ensure_ascii=False),
                    ),
                )
            conn.commit()
            return case["canonical_id"]
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def save_document(self, document: dict[str, Any], *, source_catalog: dict[str, Any],
                      case_id: str | None = None) -> str:
        source = document.get("source")
        if not isinstance(source, dict):
            raise ValueError("Document source provenance is required.")
        assert_ingestion_allowed(source)
        self._validate_source_catalog(source_catalog, source)
        conn = self._connection_factory()
        try:
            with conn.cursor() as cur:
                self._assert_current_source_approved(cur, source["source_id"])
                cur.execute(
                    """INSERT INTO court_documents
                    (canonical_id, case_id, document_type, title, document_url,
                     extracted_text, language, extraction_status, content_sha256,
                     source_id, source_record_id, source_url, retrieved_at, last_verified_at,
                     reuse_permission, restriction_status)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    ON CONFLICT (source_id, source_record_id) DO UPDATE SET
                    case_id=EXCLUDED.case_id, document_type=EXCLUDED.document_type,
                    title=EXCLUDED.title, document_url=EXCLUDED.document_url,
                    extracted_text=EXCLUDED.extracted_text, language=EXCLUDED.language,
                    extraction_status=EXCLUDED.extraction_status,
                    content_sha256=EXCLUDED.content_sha256,
                    source_url=EXCLUDED.source_url, retrieved_at=EXCLUDED.retrieved_at,
                    last_verified_at=EXCLUDED.last_verified_at, reuse_permission=EXCLUDED.reuse_permission,
                    restriction_status=EXCLUDED.restriction_status, updated_at=NOW()""",
                    (
                        document["canonical_id"], case_id, document["document_type"],
                        document.get("title"), document.get("document_url"),
                        document.get("text"), document.get("language"),
                        document.get("extraction_status", "pending"),
                        document["content_sha256"], source["source_id"],
                        source["source_record_id"], source["source_url"],
                        source["retrieved_at"], source["retrieved_at"], source["reuse_permission"],
                        source.get("restriction_status", "unknown"),
                    ),
                )
            conn.commit()
            return document["canonical_id"]
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def _validate_source_catalog(catalog: dict[str, Any], provenance: dict[str, Any]) -> None:
        if not isinstance(catalog, dict):
            raise TypeError("source_catalog must be a dictionary.")
        for key in ("source_id", "name", "jurisdiction", "source_url", "access_method"):
            if not isinstance(catalog.get(key), str) or not catalog[key].strip():
                raise ValueError(f"source_catalog.{key} is required.")
        if catalog["source_id"] != provenance["source_id"]:
            raise ValueError("Source catalogue ID does not match record provenance.")
        if catalog.get("enabled") is not True or catalog.get("reuse_permission") != "permitted":
            raise PermissionError("Source is not enabled with approved reuse permission.")
        approval = catalog.get("approval")
        required = ("reviewer", "approved_at", "evidence_url", "expires_at")
        if not isinstance(approval, dict) or any(
            not isinstance(approval.get(key), str) or not approval[key].strip()
            for key in required
        ):
            raise PermissionError("Source approval evidence is incomplete.")
        try:
            approved_at = date.fromisoformat(approval["approved_at"])
            expires_at = date.fromisoformat(approval["expires_at"])
        except ValueError as exc:
            raise PermissionError("Source approval dates must use YYYY-MM-DD.") from exc
        if approved_at > date.today() or expires_at < date.today():
            raise PermissionError("Source approval evidence is not currently valid.")
        evidence_url = urlparse(approval["evidence_url"])
        if evidence_url.scheme != "https" or not evidence_url.netloc:
            raise PermissionError("Source approval evidence URL must use HTTPS.")

    @staticmethod
    def _assert_current_source_approved(cur: Any, source_id: str) -> None:
        """Require current DB governance state; ingestion never writes approval state."""
        cur.execute(
            """SELECT enabled, reuse_permission, approval_expires_at
               FROM court_sources WHERE source_id = %s""",
            (source_id,),
        )
        row = cur.fetchone()
        if not row or row[0] is not True or row[1] != "permitted":
            raise PermissionError("Source is not currently approved in the source governance database.")
        expires_at = row[2]
        if expires_at is None:
            raise PermissionError("Source approval expiry is missing.")
        if isinstance(expires_at, str):
            try:
                expires_at = date.fromisoformat(expires_at)
            except ValueError as exc:
                raise PermissionError("Source approval expiry is invalid.") from exc
        if expires_at < date.today():
            raise PermissionError("Source approval has expired in the governance database.")
