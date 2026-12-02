# Bombay High Court Connector Pilot

## Current implementation
The adapter in `app/court_data/bombay_high_court.py` is an integration boundary, not a crawler. It accepts an injected fetch function only. It validates the returned record identifier and requires an HTTPS URL on the official Bombay High Court domain. It adds the canonical court and jurisdiction labels.

## Required before a live adapter
1. Obtain and retain the official access terms or written API/data-access approval.
2. Confirm automated retrieval, storage, indexing, commercial display and retention rights separately.
3. Record rate limits, authentication requirements, attribution and correction/takedown procedures.
4. Implement the approved fetch function using only the documented method.
5. Run a small, manually reviewed sample and compare source documents with parsed metadata.
6. Keep the source disabled until approval evidence is entered in the source registry.

## Pilot boundaries
- Fixture-driven tests only at this stage.
- No endpoint discovery, bulk scraping, CAPTCHA handling or credential sharing.
- No ingestion of sealed, protected or restricted records.
- Do not enable this source or deploy the connector to production based only on this adapter.
