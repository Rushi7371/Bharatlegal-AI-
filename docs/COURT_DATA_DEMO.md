# Offline court-data search demonstration

## Purpose
This demonstration exercises the court-data normalisation and case-number/CNR lookup flow using fictional records only. It is not connected to court websites, eCourts, a live data feed, or the production database.

## Run locally
From the repository root with Python 3.11:

```bash
python scripts/demo_court_data_search.py
python scripts/demo_court_data_search.py "WP 101/2025"
python scripts/demo_court_data_search.py "DEMO-MH-2024-0002"
```

## Test
Run the complete repository test suite:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
python scripts/validate_court_source_registry.py
```

The demo uses the isolated `demo-fixtures` source ID and `example.invalid` URL. The permission value is scoped to these synthetic fixtures; it does not approve any official source. Official source registry entries remain disabled pending documented access and reuse approval.

## Current boundary
- No HTTP requests or scraping.
- No real litigant, advocate, or case data.
- No database writes.
- No production deployment.
- No claim of live court-data coverage.


## Isolated HTTP demonstration endpoint

An optional FastAPI router is available at `app/court_data/demo_api.py`.
It exposes `GET /api/court-data/demo/search?q=WP%20101%2F2025&limit=10`
when deliberately mounted by a developer in a non-production test harness.

The router is intentionally **not mounted** by `app/main.py`. It searches
only the three fictional records in `scripts/demo_court_data_search.py`,
does not call a court portal, does not connect to PostgreSQL, and labels every
response with `mode=synthetic_demo`, `demo_only=true`,
`official_data=false`, and `live_search=false`.

Do not expose this endpoint as a live court-search feature or mount it in
production. The separate verified-data search path must be implemented only
after source permissions, database migrations, and automated checks are
validated.
