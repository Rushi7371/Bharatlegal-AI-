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
