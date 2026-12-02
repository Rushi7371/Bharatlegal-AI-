"""Explicit source approval, suspension and revocation operations.

These functions are infrastructure primitives only. They are not mounted as public
HTTP routes; callers must enforce an authenticated, authorised administrator.
"""
from __future__ import annotations

import json
from typing import Any, Callable

from .source_registry import validate_source_approval


def _required_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} is required.")
    return value.strip()


def approve_source(connection_factory: Callable[[], Any], catalog: dict[str, Any], *,
                   actor: str, rationale: str) -> None:
    actor = _required_text(actor, "actor")
    rationale = _required_text(rationale, "rationale")
    if not isinstance(catalog, dict):
        raise TypeError("catalog must be a dictionary.")
    for key in ("source_id", "name", "jurisdiction", "source_url", "access_method"):
        _required_text(catalog.get(key), f"catalog.{key}")
    if catalog.get("enabled") is not True or catalog.get("reuse_permission") != "permitted":
        raise PermissionError("Approval requires enabled=true and reuse_permission=permitted.")
    approval = validate_source_approval(catalog.get("approval"))
    conn = connection_factory()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO court_sources
                   (source_id,name,jurisdiction,source_url,access_method,reuse_permission,
                    approval_reviewer,approval_approved_at,approval_evidence_url,
                    approval_expires_at,enabled)
                   VALUES (%s,%s,%s,%s,%s,'permitted',%s,%s,%s,%s,TRUE)
                   ON CONFLICT (source_id) DO UPDATE SET
                    name=EXCLUDED.name,jurisdiction=EXCLUDED.jurisdiction,
                    source_url=EXCLUDED.source_url,access_method=EXCLUDED.access_method,
                    reuse_permission='permitted',approval_reviewer=EXCLUDED.approval_reviewer,
                    approval_approved_at=EXCLUDED.approval_approved_at,
                    approval_evidence_url=EXCLUDED.approval_evidence_url,
                    approval_expires_at=EXCLUDED.approval_expires_at,
                    enabled=TRUE,updated_at=NOW()""",
                (catalog["source_id"], catalog["name"], catalog["jurisdiction"],
                 catalog["source_url"], catalog["access_method"], approval["reviewer"],
                 approval["approved_at"], approval["evidence_url"], approval["expires_at"]),
            )
            cur.execute(
                """INSERT INTO court_data_audit
                   (entity_type,entity_id,action,source_id,actor,details)
                   VALUES ('court_source',%s,'source_approved',%s,%s,%s::jsonb)""",
                (catalog["source_id"], catalog["source_id"], actor,
                 json.dumps({"rationale": rationale, "approval": approval}, ensure_ascii=False)),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def suspend_source(connection_factory: Callable[[], Any], source_id: str, *,
                   actor: str, reason: str) -> None:
    _change_source_state(connection_factory, source_id, actor, reason,
                         permission="review_required", action="source_suspended")


def revoke_source(connection_factory: Callable[[], Any], source_id: str, *,
                  actor: str, reason: str) -> None:
    """Record rights withdrawal; use only when permission is expressly withdrawn."""
    _change_source_state(connection_factory, source_id, actor, reason,
                         permission="prohibited", action="source_revoked")


def _change_source_state(connection_factory: Callable[[], Any], source_id: str,
                         actor: str, reason: str, *, permission: str, action: str) -> None:
    source_id = _required_text(source_id, "source_id")
    actor = _required_text(actor, "actor")
    reason = _required_text(reason, "reason")
    conn = connection_factory()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """UPDATE court_sources SET enabled=FALSE,reuse_permission=%s,updated_at=NOW()
                   WHERE source_id=%s""",
                (permission, source_id),
            )
            if getattr(cur, "rowcount", 1) == 0:
                raise LookupError("Court data source was not found.")
            cur.execute(
                """INSERT INTO court_data_audit
                   (entity_type,entity_id,action,source_id,actor,details)
                   VALUES ('court_source',%s,%s,%s,%s,%s::jsonb)""",
                (source_id, action, source_id, actor,
                 json.dumps({"reason": reason}, ensure_ascii=False)),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
