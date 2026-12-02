"""Ingestion boundary; retrieval is delegated to approved source connectors."""
from .connectors import require_authorised_connector
from .provenance import assert_ingestion_allowed, canonical_json_hash, provenance_payload

def ingest_authorised_record(connector, *, source_url, source_record_id, reuse_permission, restriction_status="unknown"):
    connector = require_authorised_connector(connector)
    source = provenance_payload(source_id=connector.source_id, source_url=source_url,
        source_record_id=source_record_id, reuse_permission=reuse_permission, restriction_status=restriction_status)
    assert_ingestion_allowed(source)
    record = connector.fetch_record(source_record_id)
    if not isinstance(record, dict): raise ValueError("Connector must return a dictionary record")
    return {"source": source, "record": record, "record_sha256": canonical_json_hash(record)}
