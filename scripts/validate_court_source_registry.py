"""Validate the court-source registry and fail closed on unapproved sources."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import urlparse

REQUIRED = {"id", "name", "jurisdiction", "url", "records", "access_method",
            "reuse_permission", "enabled", "priority"}
APPROVAL_FIELDS = {"reviewer", "approved_at", "evidence_url", "expires_at"}


def validate_registry(data: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict) or not isinstance(data.get("sources"), list):
        return ["Registry must be an object containing a sources array."]
    seen: set[str] = set()
    for index, source in enumerate(data["sources"]):
        prefix = f"sources[{index}]"
        if not isinstance(source, dict):
            errors.append(f"{prefix} must be an object.")
            continue
        missing = REQUIRED - source.keys()
        if missing:
            errors.append(f"{prefix} missing fields: {', '.join(sorted(missing))}.")
            continue
        source_id = source["id"]
        if not isinstance(source_id, str) or not source_id.strip():
            errors.append(f"{prefix}.id must be a non-empty string.")
        elif source_id in seen:
            errors.append(f"Duplicate source id: {source_id}.")
        else:
            seen.add(source_id)
        parsed = urlparse(source["url"] if isinstance(source["url"], str) else "")
        if parsed.scheme != "https" or not parsed.netloc:
            errors.append(f"{prefix}.url must be an absolute HTTPS URL.")
        if not isinstance(source["records"], list) or not source["records"]:
            errors.append(f"{prefix}.records must be a non-empty list.")
        if not isinstance(source["enabled"], bool):
            errors.append(f"{prefix}.enabled must be boolean.")
        if source["reuse_permission"] not in {"unknown", "review_required", "permitted", "prohibited"}:
            errors.append(f"{prefix}.reuse_permission is invalid.")
        if source["enabled"]:
            approval = source.get("approval")
            if source["reuse_permission"] != "permitted":
                errors.append(f"{prefix} is enabled without permitted reuse permission.")
            if not isinstance(approval, dict) or not APPROVAL_FIELDS.issubset(approval):
                errors.append(f"{prefix} is enabled without complete approval evidence.")
            elif not all(isinstance(approval.get(key), str) and approval[key].strip()
                         for key in APPROVAL_FIELDS):
                errors.append(f"{prefix}.approval fields must all be non-empty strings.")
    return errors


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/court_sources/registry.json")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Registry validation failed: {exc}", file=sys.stderr)
        return 2
    errors = validate_registry(data)
    if errors:
        print("\\n".join(errors), file=sys.stderr)
        return 1
    print(f"Registry valid: {len(data['sources'])} source(s); enabled sources have approval evidence.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
