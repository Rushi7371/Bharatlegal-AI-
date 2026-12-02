"""Provenance, integrity and ingestion permission checks."""
import hashlib, json
from datetime import datetime, timezone

def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def canonical_json_hash(value: dict) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return sha256_text(payload)

def provenance_payload(*, source_id, source_url, source_record_id, reuse_permission, restriction_status="unknown"):
    if reuse_permission not in {"unknown", "review_required", "permitted", "prohibited"}:
        raise ValueError("Invalid reuse_permission")
    if not source_id or not source_url or not source_record_id:
        raise ValueError("Source id, URL and source record id are required")
    return {"source_id": source_id, "source_url": source_url, "source_record_id": source_record_id,
            "retrieved_at": datetime.now(timezone.utc).isoformat(), "reuse_permission": reuse_permission,
            "restriction_status": restriction_status}

def assert_ingestion_allowed(source):
    if source.get("reuse_permission") != "permitted":
        raise PermissionError("Ingestion blocked: reuse permission is not approved.")
    if source.get("restriction_status") in {"restricted", "sealed", "protected"}:
        raise PermissionError("Ingestion blocked: record is restricted, sealed or protected.")
