"""Connector contracts. Only documented or expressly authorised access is allowed."""
from typing import Any, Protocol

class AuthorisedSourceConnector(Protocol):
    source_id: str
    def fetch_record(self, source_record_id: str) -> dict[str, Any]: ...

class ConnectorNotConfigured(RuntimeError): pass

def require_authorised_connector(connector):
    if connector is None:
        raise ConnectorNotConfigured("No authorised connector configured; do not bypass access controls.")
    return connector
