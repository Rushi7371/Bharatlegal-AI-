# BharatLegal Independent Court-Data Engine

## Scope
National-capable architecture, validated first in Maharashtra. This is a foundation, not a claim of live nationwide data coverage.

## Layers
1. Source registry: owner, jurisdiction, record types, access method, terms, reuse permission, restrictions and review date.
2. Connectors: official/authorised API, feed or permitted download adapters.
3. Ingestion: queue, validation, normalisation, hashes, deduplication and errors.
4. Canonical data: courts, cases, parties, advocates, hearings, documents and versions.
5. Storage: PostgreSQL metadata/search and object storage for permitted source documents.
6. API: CNR, case number/year, court, permitted party/advocate fields and document full-text search.
7. Monitoring: source health, freshness, coverage, parse failures and corrections.

## Initial priorities
Bombay High Court; eCourts Services; eCourts Judgment Search; NJDG for aggregated statistics; Supreme Court; India Code and Maharashtra Law and Judiciary for legislation. Legislation sources are not case-record archives.

Every source starts disabled with reuse permission review_required. Enable only after access terms, privacy restrictions and commercial reuse rights are documented.

## Deployment
Keep production partner integration untouched. Develop on feature/independent-court-data-engine. Test with fixtures first. Add PostgreSQL and object storage only after Railway configuration and backup plans are approved. Integrate behind a feature flag after source permissions are approved.

## Non-goals
No production crawling, CAPTCHA bypass, restricted-record ingestion, bulk personal-data harvesting or claim of nationwide coverage in this milestone.
