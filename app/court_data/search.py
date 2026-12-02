"""Approved-source-only PostgreSQL case and document search."""
from __future__ import annotations

from typing import Any, Callable

CASE_SEARCH_SQL = """
SELECT c.canonical_id, c.jurisdiction, c.court_name, c.case_number, c.case_year,
       c.cnr, c.case_type, c.status, c.source_id, c.source_url, c.retrieved_at
FROM court_cases AS c
JOIN court_sources AS s ON s.source_id = c.source_id
WHERE s.enabled = TRUE
  AND s.reuse_permission = 'permitted'
  AND s.approval_reviewer IS NOT NULL AND btrim(s.approval_reviewer) <> ''
  AND s.approval_approved_at IS NOT NULL
  AND s.approval_evidence_url LIKE 'https://%'
  AND s.approval_expires_at >= CURRENT_DATE
  AND (
      (%(cnr)s <> '' AND upper(c.cnr) = upper(%(cnr)s))
      OR
      (%(case_number_normalised)s <> ''
       AND position(%(case_number_normalised)s in c.case_number_normalised) > 0)
  )
ORDER BY c.updated_at DESC
LIMIT %(limit)s
"""

DOCUMENT_SEARCH_SQL = """
SELECT d.canonical_id, d.document_type, d.title, d.document_url,
       d.source_id, d.source_url, d.retrieved_at
FROM court_documents AS d
JOIN court_sources AS s ON s.source_id = d.source_id
WHERE s.enabled = TRUE
  AND s.reuse_permission = 'permitted'
  AND s.approval_reviewer IS NOT NULL AND btrim(s.approval_reviewer) <> ''
  AND s.approval_approved_at IS NOT NULL
  AND s.approval_evidence_url LIKE 'https://%'
  AND s.approval_expires_at >= CURRENT_DATE
  AND d.reuse_permission = 'permitted'
  AND d.restriction_status NOT IN ('sealed', 'restricted', 'protected')
  AND d.search_vector @@ websearch_to_tsquery('simple', %(query)s)
ORDER BY ts_rank(d.search_vector, websearch_to_tsquery('simple', %(query)s)) DESC
LIMIT %(limit)s
"""


def validate_limit(limit: int, maximum: int = 100) -> int:
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")
    if isinstance(maximum, bool) or not isinstance(maximum, int) or maximum < 1:
        raise ValueError("maximum must be a positive integer")
    return min(limit, maximum)


def _rows_as_dicts(cursor: Any, rows: list[Any]) -> list[dict[str, Any]]:
    description = getattr(cursor, "description", None)
    if not description:
        return [dict(row) if isinstance(row, dict) else {"row": row} for row in rows]
    names = [column[0] for column in description]
    return [dict(zip(names, row)) for row in rows]


def search_cases(connection_factory: Callable[[], Any], query: str, limit: int = 20) -> list[dict[str, Any]]:
    """Search only records whose source has current approval evidence."""
    if not callable(connection_factory):
        raise TypeError("connection_factory must be callable")
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Enter a case number or CNR to search.")
    bounded_limit = validate_limit(limit)
    clean = " ".join(query.split())
    normalised = clean.casefold()
    conn = connection_factory()
    try:
        with conn.cursor() as cur:
            cur.execute("SET TRANSACTION READ ONLY")
            cur.execute(CASE_SEARCH_SQL, {
                "cnr": clean,
                "case_number_normalised": normalised,
                "limit": bounded_limit,
            })
            rows = cur.fetchall()
            return _rows_as_dicts(cur, rows)
    finally:
        conn.close()

def search_documents(connection_factory: Callable[[], Any], query: str, limit: int = 20) -> list[dict[str, Any]]:
    """Search only reusable documents from currently approved sources."""
    if not callable(connection_factory):
        raise TypeError("connection_factory must be callable")
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Enter search terms.")
    bounded_limit = validate_limit(limit)
    clean = " ".join(query.split())
    conn = connection_factory()
    try:
        with conn.cursor() as cur:
            cur.execute("SET TRANSACTION READ ONLY")
            cur.execute(DOCUMENT_SEARCH_SQL, {
                "query": clean,
                "limit": bounded_limit,
            })
            rows = cur.fetchall()
            return _rows_as_dicts(cur, rows)
    finally:
        conn.close()
