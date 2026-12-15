# BharatLegal AI — Data Inventory Baseline v1

**Status:** Repository-derived engineering inventory, not a legal retention schedule or compliance certification.
**Reviewed source:** `app/main.py` on the development branch.
**Important:** This inventory describes storage structures confirmed in source. Hosting logs, provider-side copies and backups are external systems and require separate evidence.

## 1. Confirmed SQLite account-database records

| Category | Confirmed structures / fields | Current behaviour and boundary |
|---|---|---|
| Account identity and credentials | `users`: id, email, password_hash, password_salt, created_at | Password verifier and account identifier stored in SQLite. Public registration is disabled by default. |
| Sessions | `sessions`: token_hash, user_id, expires_at, created_at, plus `mfa_verified_until` | Session token is stored as a hash; session revocation is supported. |
| Cloud matters | `matters`: id, user_id, payload, created_at, updated_at | Matter payload is stored as JSON text in SQLite. Ownership and share access are enforced in application paths. |
| Matter sharing | `matter_shares` and associated share audit/schema helpers | Share state/role and access history are application-managed. Exact retention and deletion behaviour needs separate review. |
| Privacy preferences | `privacy_consents`: user_id, purpose, notice_version, granted, updated_at | Current preference per purpose; consent gates protect selected processing routes. This is not proof that historical provider copies are deleted. |
| Privacy requests | `privacy_requests`: id, user_id, request_type, message, status, created_at, updated_at; review metadata/audit added by privacy admin schema | Requests are recorded and reviewed. Receipt does not itself perform access, correction or erasure. |
| Retention policy metadata | `privacy_retention_policies`: category, retention_days, rationale, reviewer, reviewed_at, updated_at | Policy metadata only. API explicitly reports automatic deletion disabled. |
| Privacy incidents | `privacy_incidents` and `privacy_incident_audit` | Incident workflow and append-only audit; does not itself prove regulatory notification or containment outside the app. |
| Matter documents | `matter_documents`: id, user_id, matter_id, filename, content_type, size_bytes, sha256, encrypted_content, key_version, status, created_at, deleted_at | Encrypted document bytes are stored in SQLite. Soft deletion changes status and blocks normal access; encrypted bytes remain. |
| Document audit | `document_audit`: document_id, user_id, action, metadata, created_at | Append-only audit triggers. Metadata should remain minimal and must not contain document contents. |
| Legal holds | `legal_holds`: id, matter_id, user_id, reason, reference, status, created_by, created_at, released_by, released_at, release_note | Matter-level hold records. Current enforcement checked by document soft-delete path; do not assume it protects every data category. |
| Legal-hold audit | `legal_hold_audit`: hold_id, actor, action, note, created_at | Append-only audit triggers. |

## 2. Confirmed application processing boundaries

- AI chat, drafting, uploaded-document analysis, exam content generation and scan translation require sign-in and affirmative current-version `ai_processing` preference before model calls, as described by repository documentation.
- Cloud matter/saved-case routes, court-data routes and BHASHINI routes have purpose-specific consent checks.
- Purpose withdrawal blocks future application calls at those gates; it does not recall content already sent to a processor.
- Document uploads support PDF, DOCX, TXT, PNG and JPEG with a 12 MB application limit. The source stores encrypted bytes and a SHA-256 integrity digest.
- Document soft-delete is not physical purge.
- User JSON export is account-scoped and excludes third-party copies, transient logs and backups.
- Privacy request resolution/rejection records operator review; it does not automatically perform correction or erasure.
- Legal-hold enforcement currently blocks document soft-delete for a held matter. Do not treat this as comprehensive e-discovery or hold coverage.

## 3. Categories explicitly listed by the retention inventory

The application retention inventory lists these eight categories:
1. `account_sessions` — account and session records; SQLite account database.
2. `matter_records` — cloud matters and saved cases; SQLite matters table.
3. `privacy_requests` — data-rights requests; SQLite privacy request tables.
4. `security_audit` — privacy/security audit events; SQLite append-only audit tables.
5. `incident_records` — security incident register; SQLite incident tables.
6. `application_logs` — hosting/platform logging systems.
7. `provider_copies` — independent AI, court-data and translation providers.
8. `backups` — hosting backup systems.

These are inventory categories, not a declaration that a retention duration has been legally approved. Each category must be mapped to actual tables, fields, processors and backup stores before any retention job is built.

## 4. External systems — evidence still required

| System | What must be confirmed | Current evidence status |
|---|---|---|
| AI providers | Provider/model, request/response logging, region, retention, training use, deletion options, contract | Not established by this SQLite schema inventory |
| Bhashini | Pipeline/service, data flow, provider retention, deletion support and terms | Requires provider/contract verification |
| Court-data sources | Source-specific terms, query logging and retention | Requires source-by-source verification |
| Railway/platform logs | Log categories, access, region, retention and export | Separate hosting configuration |
| Backups/snapshots | Backup type, cadence, encryption, access, region, expiry, restore process | Separate hosting configuration |
| Temporary files | OCR/PDF conversion/temp directory lifecycle and cleanup | Requires code/runtime inspection |
| Email delivery | Provider, message content, bounce logs, retention and deletion | No recovery email provider selected in current recovery design |
| User devices / downloaded exports | Local copies and user-controlled copies | Outside direct application deletion control |

## 5. Data inventory gaps to close

1. Trace every table created by `app/main.py` and any imported modules; identify whether each contains personal, confidential, legal-matter or security data.
2. Inspect all API export code and verify exact fields exported, including matter shares and documents.
3. Trace document processing for temporary files, OCR output, previews and derived translations.
4. Confirm whether prompts, completions, court queries or provider identifiers are persisted in application tables or logs.
5. Map matter-share revocation, owner deletion and shared-user access behaviour.
6. Obtain actual Railway backup/log settings and provider terms rather than assuming defaults.
7. Record a responsible data owner and legal/privacy reviewer for each category.
8. Approve retention trigger and period per purpose, including hold exceptions, before writing automatic deletion logic.

## 6. Safe next implementation

Build a read-only inventory report from schema metadata and explicitly registered external categories. It should report table/column names, row counts only where safe, configured retention metadata, missing policy owners and unknown external systems. It must not read or print user payloads, document bytes, password hashes, session hashes, tokens or privacy-request message contents.

A dry-run deletion planner may be considered only after the field-level inventory and legal/privacy policy are approved. It must report candidates and hold conflicts without modifying any row or file.

## 7. Acceptance boundary

This document is a source-derived inventory baseline. It does not certify compliance with the DPDP Act or any other law, does not set legal retention periods, and does not authorise deletion. Production data, secrets, backups and hosting configuration have not been accessed or changed by this inventory exercise.
