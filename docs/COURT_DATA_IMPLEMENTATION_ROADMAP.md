# Court Data Engine Roadmap

## Milestone 0 — Foundation
Canonical models, provenance helpers, authorised connector contract, PostgreSQL schema draft, source registry and compliance gates. No production ingestion.

## Milestone 1 — Source diligence
Approve access and reuse conditions for Bombay High Court, eCourts Services, eCourts Judgment Search and one Maharashtra district source.

## Milestone 2 — First connector
Implement a fixture-tested Bombay High Court connector only after access approval. Validate a small permitted sample, versions, OCR and provenance.

## Milestone 3 — Search MVP
CNR/case number search only where approved source fields exist; judgment full-text search, source links, retrieval dates and stale-data indicators. Successful case/document ingestion must update last_verified_at; freshness windows must be configured per source and shown as retrieval age, not represented as live court status.

## Milestone 4 — Maharashtra expansion
Add Pune and Chhatrapati Sambhajinagar district sources only where authorised. Add freshness and coverage dashboards.

## Milestone 5 — National expansion
Add Supreme Court, High Courts, district courts and tribunals through the same connector contract.

## Release gates
Fixture tests pass; permission gate enforced; provenance visible; privacy/security review and backup/restore test pass; existing partner API remains until replacement coverage/reliability is measured.

## Metrics
Approved coverage, retrieval/parse rate, duplicate/correction rate, source-to-index delay, record freshness, search latency, source-link accuracy and cost per indexed document.
