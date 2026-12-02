"""Load and validate approved source metadata from the repository registry."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

APPROVAL_FIELDS = ("reviewer", "approved_at", "evidence_url", "expires_at")


def validate_source_approval(approval: Any, *, today: date | None = None) -> dict[str, str]:
    if not isinstance(approval, dict) or any(
        not isinstance(approval.get(key), str) or not approval[key].strip()
        for key in APPROVAL_FIELDS
    ):
        raise PermissionError("Source approval evidence is incomplete.")
    try:
        approved = date.fromisoformat(approval["approved_at"])
        expires = date.fromisoformat(approval["expires_at"])
    except ValueError as exc:
        raise ValueError("Approval dates must use YYYY-MM-DD.") from exc
    current = today or date.today()
    if approved > current:
        raise PermissionError("Source approval date cannot be in the future.")
    if expires < current:
        raise PermissionError("Source approval evidence has expired.")
    evidence = urlparse(approval["evidence_url"])
    if evidence.scheme != "https" or not evidence.netloc:
        raise PermissionError("Source approval evidence URL must use HTTPS.")
    return {key: approval[key].strip() for key in APPROVAL_FIELDS}


def source_catalog_from_registry(path: str | Path, source_id: str) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    sources = data.get("sources") if isinstance(data, dict) else None
    if not isinstance(sources, list):
        raise ValueError("Source registry must contain a sources list.")
    matches = [item for item in sources if isinstance(item, dict) and item.get("id") == source_id]
    if len(matches) != 1:
        raise LookupError(f"Expected exactly one registry entry for source {source_id!r}.")
    item = matches[0]
    if item.get("enabled") is not True or item.get("reuse_permission") != "permitted":
        raise PermissionError("Source is disabled or reuse permission is not approved.")
    approval = validate_source_approval(item.get("approval"))
    return {
        "source_id": item["id"],
        "name": item["name"],
        "jurisdiction": item["jurisdiction"],
        "source_url": item["url"],
        "access_method": item["access_method"],
        "reuse_permission": item["reuse_permission"],
        "enabled": item["enabled"],
        "approval": approval,
    }
