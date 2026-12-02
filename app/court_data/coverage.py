"""Read-only coverage summary for the independent court-data index.

Only sources with current recorded reuse approval contribute indexed counts.
This is an index coverage report, not a measure of live court-portal coverage.
"""
from __future__ import annotations

from typing import Any, Callable

COVERAGE_SQL = """
SELECT s.source_id, s.name, s.jurisdiction,
       (s.enabled = TRUE
        AND s.reuse_permission = 'permitted'
        AND s.approval_reviewer IS NOT NULL
        AND btrim(s.approval_reviewer) <> ''
        AND s.approval_approved_at IS NOT NULL
        AND s.approval_evidence_url LIKE 'https://%'
        AND s.approval_expires_at >= CURRENT_DATE) AS approved,
       COUNT(DISTINCT c.canonical_id) FILTER (WHERE
          s.enabled = TRUE AND s.reuse_permission = 'permitted'
          AND s.approval_reviewer IS NOT NULL AND btrim(s.approval_reviewer) <> ''
          AND s.approval_approved_at IS NOT NULL
          AND s.approval_evidence_url LIKE 'https://%'
          AND s.approval_expires_at >= CURRENT_DATE) AS case_count,
       COUNT(DISTINCT d.canonical_id) FILTER (WHERE
          s.enabled = TRUE AND s.reuse_permission = 'permitted'
          AND s.approval_reviewer IS NOT NULL AND btrim(s.approval_reviewer) <> ''
          AND s.approval_approved_at IS NOT NULL
          AND s.approval_evidence_url LIKE 'https://%'
          AND s.approval_expires_at >= CURRENT_DATE
          AND d.reuse_permission = 'permitted'
          AND d.restriction_status NOT IN ('sealed', 'restricted', 'protected')) AS document_count,
       GREATEST(MAX(c.last_verified_at), MAX(d.last_verified_at)) AS last_verified_at,
       COUNT(DISTINCT j.job_id) FILTER (WHERE j.status = 'failed') AS failed_job_count
FROM court_sources AS s
LEFT JOIN court_cases AS c ON c.source_id = s.source_id
LEFT JOIN court_documents AS d ON d.source_id = s.source_id
LEFT JOIN court_ingestion_jobs AS j ON j.source_id = s.source_id
GROUP BY s.source_id, s.name, s.jurisdiction, s.enabled, s.reuse_permission,
         s.approval_reviewer, s.approval_approved_at, s.approval_evidence_url,
         s.approval_expires_at
ORDER BY s.jurisdiction, s.name
"""


def _as_dicts(cursor: Any, rows: list[Any]) -> list[dict[str, Any]]:
    description = getattr(cursor, "description", None)
    if description:
        columns = [column[0] for column in description]
        return [dict(zip(columns, row)) for row in rows]
    return [dict(row) if isinstance(row, dict) else {} for row in rows]


def get_coverage_summary(connection_factory: Callable[[], Any]) -> dict[str, Any]:
    """Return approved-source index coverage using a read-only DB transaction."""
    if not callable(connection_factory):
        raise TypeError("connection_factory must be callable")
    conn = connection_factory()
    try:
        with conn.cursor() as cur:
            cur.execute("SET TRANSACTION READ ONLY")
            cur.execute(COVERAGE_SQL)
            sources = _as_dicts(cur, cur.fetchall())
    finally:
        conn.close()

    # Suppress all indexed counts for sources whose current approval is invalid.
    safe_sources = []
    for source in sources:
        approved = source.get("approved") is True
        safe_sources.append({
            "source_id": source.get("source_id"),
            "name": source.get("name"),
            "jurisdiction": source.get("jurisdiction"),
            "approval_status": "approved" if approved else "not_approved",
            "case_count": int(source.get("case_count") or 0) if approved else 0,
            "document_count": int(source.get("document_count") or 0) if approved else 0,
            "last_verified_at": source.get("last_verified_at") if approved else None,
            "failed_job_count": int(source.get("failed_job_count") or 0) if approved else 0,
        })

    approved_sources = [item for item in safe_sources if item["approval_status"] == "approved"]
    return {
        "mode": "indexed_coverage",
        "live_search": False,
        "notice": "Counts describe indexed records from sources with current recorded reuse approval. They do not represent live court-portal coverage or current case status.",
        "source_count": len(safe_sources),
        "approved_source_count": len(approved_sources),
        "not_approved_source_count": len(safe_sources) - len(approved_sources),
        "case_count": sum(item["case_count"] for item in safe_sources),
        "document_count": sum(item["document_count"] for item in safe_sources),
        "failed_job_count": sum(item["failed_job_count"] for item in safe_sources),
        "sources": safe_sources,
    }
