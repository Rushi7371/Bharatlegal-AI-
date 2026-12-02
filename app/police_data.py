"""Public Maharashtra police-service catalogue.

This module intentionally links to official public services only. It does not
scrape portals, access CCTNS, or ingest personal data from FIR documents.
"""
from __future__ import annotations

PUBLIC_POLICE_SERVICES = [
    {
        "id": "maharashtra-published-firs",
        "name": "Maharashtra published FIR search",
        "jurisdiction": "Maharashtra",
        "url": "https://citizen.mahapolice.gov.in/citizen/mh/PublishedFIRs.aspx",
        "access": "official_public_portal",
        "integration_status": "portal_link_only",
        "search_constraints": {
            "start_date_after": "2017-01-01",
            "maximum_date_interval_days": 90,
        },
    },
    {
        "id": "maharashtra-police-citizen",
        "name": "Maharashtra Police citizen services",
        "jurisdiction": "Maharashtra",
        "url": "https://citizen.mahapolice.gov.in/",
        "access": "official_public_portal",
        "integration_status": "portal_link_only",
    },
    {
        "id": "maharashtra-police",
        "name": "Maharashtra Police",
        "jurisdiction": "Maharashtra",
        "url": "https://www.mahapolice.gov.in/",
        "access": "official_public_portal",
        "integration_status": "portal_link_only",
    },
    {
        "id": "national-digital-police",
        "name": "National Digital Police Portal",
        "jurisdiction": "India",
        "url": "https://digitalpolice.gov.in/",
        "access": "official_public_portal",
        "integration_status": "portal_link_only",
    },
]


def public_police_catalogue() -> dict:
    """Return source links and an explicit statement of integration limits."""
    return {
        "mode": "official_portal_directory",
        "live_records_connected": False,
        "private_cctns_access": False,
        "personal_data_ingestion": False,
        "notice": (
            "These are links to official public services, not a BharatLegal FIR database. "
            "Portal searches and access restrictions remain controlled by the source authority."
        ),
        "services": [dict(item) for item in PUBLIC_POLICE_SERVICES],
    }
