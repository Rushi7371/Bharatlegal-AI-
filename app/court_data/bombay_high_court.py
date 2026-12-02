"""Bombay High Court adapter boundary.

This adapter deliberately performs no HTTP requests. Supply a separately reviewed,
authorised fetch function only after the court's access terms and reuse rights are
documented. It does not discover endpoints or bypass portal controls.
"""
from __future__ import annotations

from collections.abc import Callable
from typing import Any
from urllib.parse import urlparse

from .connectors import ConnectorNotConfigured


class BombayHighCourtConnector:
    source_id = "bombay-hc"
    allowed_hosts = {"bombayhighcourt.gov.in"}

    def __init__(self, authorised_fetch: Callable[[str], dict[str, Any]] | None = None):
        self._authorised_fetch = authorised_fetch

    @classmethod
    def _validate_source_url(cls, value: Any) -> str:
        if not isinstance(value, str):
            raise ValueError("Source URL must be a string.")
        parsed = urlparse(value)
        host = (parsed.hostname or "").lower()
        if parsed.scheme != "https" or not any(
            host == allowed or host.endswith("." + allowed)
            for allowed in cls.allowed_hosts
        ):
            raise ValueError("Record URL is not on the approved Bombay High Court HTTPS domain.")
        return value

    def fetch_record(self, source_record_id: str) -> dict[str, Any]:
        if self._authorised_fetch is None:
            raise ConnectorNotConfigured(
                "Bombay High Court connector has no approved fetch function configured."
            )
        if not isinstance(source_record_id, str) or not source_record_id.strip():
            raise ValueError("A non-empty source record id is required.")

        raw = self._authorised_fetch(source_record_id)
        if not isinstance(raw, dict):
            raise ValueError("Approved fetch function must return a dictionary.")
        required = {"record_id", "document_type", "source_url"}
        missing = required - raw.keys()
        if missing:
            raise ValueError("Bombay High Court record missing fields: " + ", ".join(sorted(missing)))
        if str(raw["record_id"]) != source_record_id:
            raise ValueError("Returned record id does not match the requested id.")

        result = dict(raw)
        result["source_url"] = self._validate_source_url(raw["source_url"])
        result["court_name"] = "Bombay High Court"
        result["jurisdiction"] = "Maharashtra"
        return result
