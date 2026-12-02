# Canonical Case and Document Normalisation

## Purpose
Provide one stable internal representation for records returned by separately approved court connectors. This layer is source-preserving: it does not infer missing fields, merge parties across sources, or claim that a record is publicly reusable.

## Case normalisation
- Requires source ID, source record ID, court name and jurisdiction.
- Retains source case number and CNR as supplied.
- Adds a whitespace-collapsed, case-folded case-number search helper while preserving the original value.
- Keeps case year, case type, status, filing date, parties and advocates only when supplied.
- Creates a deterministic, source-scoped canonical ID. Cross-source entity resolution is intentionally deferred.

## Document normalisation
- Requires a document type and source identity.
- Preserves title, URL, language and extracted text when supplied.
- Marks extraction complete only when non-empty text is present.
- Computes SHA-256 over extracted text; when text is absent, hashes the source payload and leaves extraction pending.

## Important boundaries
- The source permission gate remains a separate mandatory step before ingestion.
- A canonical ID is an internal stable key, not proof that two source records describe the same case.
- Party and advocate names are not deduplicated or enriched.
- Do not expose this normalisation API in production until database persistence, access controls, retention and correction workflows are implemented.
