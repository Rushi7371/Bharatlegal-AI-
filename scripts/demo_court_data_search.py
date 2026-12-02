"""Run a local, synthetic court-data search demonstration.

No network calls, official records, personal data, or production database access.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone

from app.court_data.normalise import normalise_case
from app.court_data.provenance import provenance_payload

FIXTURE_SOURCE = {
    "source_id": "demo-fixtures",
    "source_url": "https://example.invalid/fixture-data",
    "source_record_id": "",
    "retrieved_at": datetime(2026, 1, 1, tzinfo=timezone.utc).isoformat(),
    "reuse_permission": "permitted",
    "restriction_status": "unknown",
}

# Entirely fictional records for demonstrating schema and search behaviour.
FIXTURES = [
    {
        "record_id": "DEMO-001", "court_name": "Bombay High Court (demo)",
        "jurisdiction": "Maharashtra", "case_number": "WP 101/2025",
        "case_year": 2025, "case_type": "Writ Petition", "status": "Pending",
        "cnr": "DEMO-MH-2025-0001",
    },
    {
        "record_id": "DEMO-002", "court_name": "Bombay High Court (demo)",
        "jurisdiction": "Maharashtra", "case_number": "CRA 22/2024",
        "case_year": 2024, "case_type": "Civil Revision Application", "status": "Disposed",
        "cnr": "DEMO-MH-2024-0002",
    },
    {
        "record_id": "DEMO-003", "court_name": "Pune District Court (demo)",
        "jurisdiction": "Maharashtra", "case_number": "RCS 8/2026",
        "case_year": 2026, "case_type": "Regular Civil Suit", "status": "Pending",
        "cnr": "DEMO-PN-2026-0003",
    },
]


def build_index() -> list[dict]:
    index = []
    for fixture in FIXTURES:
        source = dict(FIXTURE_SOURCE)
        source["source_record_id"] = fixture["record_id"]
        case = normalise_case(fixture, source)
        index.append(case)
    return index


def search_cases(query: str, records: list[dict] | None = None) -> list[dict]:
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Enter a case number or CNR to search.")
    needle = query.strip().casefold()
    records = build_index() if records is None else records
    matches = []
    for record in records:
        fields = (
            record.get("case_number") or "",
            record.get("case_number_normalised") or "",
            record.get("cnr") or "",
        )
        if any(needle in value.casefold() for value in fields):
            matches.append(record)
    return matches


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", help="Case number or CNR (e.g. WP 101/2025)")
    args = parser.parse_args()
    if not args.query:
        print("Synthetic fixture index (not official court data)")
        for item in build_index():
            print(f"- {item['case_number']} | {item['court_name']} | {item['status']}")
        print("\nSearch: python scripts/demo_court_data_search.py 'WP 101/2025'")
        return
    results = search_cases(args.query)
    print(json.dumps({
        "demo_only": True,
        "notice": "Synthetic fixtures only. Not official court records or live court search.",
        "query": args.query,
        "count": len(results),
        "results": results,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
