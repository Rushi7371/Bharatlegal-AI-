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

## 8. Expanded source audit — imported modules and court-data database

A follow-up read-only source review expanded the scope beyond `app/main.py`. The following schema declarations were confirmed in the development branch. This is a code-level inventory; it does not prove that every table has been created in production or contains rows.

### 8.1 Additional SQLite tables

| Source module | Confirmed tables | Data class / purpose |
|---|---|---|
| `app/advocate_intake.py` | `advocate_applications`, `advocate_application_audit` | Encrypted advocate application payload, workflow state, consent/notice metadata, reviewer reference and audit events. Withdrawal nulls the active encrypted payload; audit history remains. |
| `app/matter_sharing.py` | `matter_shares`, `matter_share_audit` | Matter access grants, recipient account reference, role, status and share/revocation audit. |
| `app/staff_mfa_store.py` | `staff_mfa`, `staff_mfa_recovery_codes`, `staff_mfa_audit` | Encrypted TOTP secret and state, salted recovery-code digests and consumption timestamps, security audit events. |
| `app/main.py` — police FIR workflow | `police_fir_records`, `police_fir_audit`, `police_fir_documents`, `police_fir_document_audit`, `police_fir_briefs`, `police_fir_timeline_events`, `police_fir_document_checklist` | FIR/case-workflow records, associated documents and derived brief/timeline/checklist records. Treat as highly confidential legal/personal data; field-level retention and access review remains required. |

The 21 SQLite table declarations in `app/main.py` plus the declarations above in imported modules give 28 distinct SQLite table names in the reviewed source set. This count is a static source count, not a production database inventory.

### 8.2 Separate court-data database schema

The court-data subsystem declares a separate PostgreSQL-oriented schema in `app/court_data/schema.sql` and migration tracking in `app/court_data/migrations.py`:

| Table | Confirmed data scope |
|---|---|
| `court_sources` | Source identity, jurisdiction, URL, access method, reuse permission, terms review and approval evidence/expiry. |
| `court_cases` | Canonical case identity, court/jurisdiction, case identifiers, status/dates, source provenance, parties and advocates JSON. |
| `court_documents` | Document metadata, source provenance, extraction status/text, language, hashes and reuse/restriction status. |
| `court_ingestion_jobs` | Source ingestion queue, attempts, status and error summaries. |
| `court_data_audit` | Entity/action/source/actor audit events and JSON details. |
| `court_schema_migrations` | Migration name, checksum and applied timestamp. |

The court schema includes case party/advocate fields and extracted document text. These fields can contain personal or confidential information and require explicit access, retention, source-licensing and deletion review. The schema alone does not establish whether a particular court source is approved for reuse.

### 8.3 Newly identified lifecycle and governance gaps

1. **Cross-database deletion:** account SQLite matters/documents and the separate court-data PostgreSQL store need distinct ownership and deletion rules. Do not assume account erasure should delete shared/public-source court records.
2. **FIR-derived records:** define whether briefs, timelines, checklists and attached documents are deleted, retained under a hold, or regenerated when a parent FIR record changes.
3. **Advocate intake:** encrypted application data and its audit events have different lifecycles. Withdrawal clears the active payload but does not erase audit history; define a reviewed retention rule for both.
4. **Matter sharing:** owner deletion, share revocation and recipient access must be tested together. Share audit metadata can outlive active access.
5. **Staff MFA:** encrypted secrets, recovery-code digests and security audit records need separate retention and staff offboarding rules.
6. **Court source records:** source approvals, source terms, ingestion jobs, case metadata, extracted text and audit records need source-specific retention and lawful-reuse decisions.
7. **Schema deployment evidence:** migrations are declared in source; verify applied migration state only in an approved non-production environment. No production database was inspected for this review.

## 9. Revised safe next step

Create a synthetic-data lifecycle test matrix spanning account deletion, matter deletion, share revocation, FIR parent/derived records, advocate withdrawal, staff offboarding and court-source removal. Verify that each operation preserves legal holds and required audit evidence, and that no unrelated account or independently governed court record is deleted. Keep this as test-only work until a privacy/legal reviewer approves the retention and erasure policy.

## 10. Export and deletion route audit — confirmed functional gaps

A read-only review of `privacy_export`, matter sharing, advocate intake and private FIR routes found the following. These findings describe the current source implementation, not legal conclusions.

### 10.1 Account export is narrower than the complete account data inventory

The current `GET /api/privacy/export` implementation exports:
- Account email and account creation timestamp.
- Owned matter JSON payloads and their timestamps.
- Privacy consent preferences.
- Privacy request messages, status and timestamps.

The route does **not** currently export the following source-confirmed account-linked records:
- Matter-share grants and share audit history.
- Encrypted matter documents or a safe document manifest.
- Advocate application data (which requires the dedicated advocate encryption key to decrypt) and its review audit.
- Private FIR records, attachment manifests, saved briefs, timelines, checklists and related audit history.
- Staff MFA data. This is security-authenticator material and should not be returned as ordinary user export; instead it needs a separate security/account-recovery disclosure policy.
- Court-data PostgreSQL records are a separate store and are not included.

The existing export scope note already excludes provider-side copies, transient server logs, backups and independently held third-party data. It should also make the above in-app omissions explicit until a reviewed export implementation covers them.

### 10.2 Deletion route coverage is not uniform

- Cloud matter deletion now blocks active legal holds and any remaining matter-document rows. It does not implement physical document purge.
- Matter-share revocation disables current access and retains share audit history. No complete account-closure/share-owner lifecycle was confirmed in the reviewed routes.
- Advocate withdrawal nulls the encrypted application payload and retains audit events. This is an application withdrawal action, not complete account erasure.
- Private FIR parent deletion removes the parent FIR, attachment rows and saved brief rows; it writes document/parent audit events and soft-deletes checklist/timeline rows. No legal-hold check was found in the inspected FIR deletion route. Treat FIR preservation under litigation hold as an unresolved gap.
- Court-data source/case/document retention is managed in a separate PostgreSQL-oriented subsystem; no account-level erasure route was confirmed for those source-governed records.

### 10.3 Required follow-up before claiming complete data access or erasure

1. Amend the export response scope note immediately to list the omitted in-app categories; do not imply the current export is a complete account archive.
2. Design a versioned export manifest that enumerates each account-linked category, reports included/excluded and why, and never emits password hashes, session tokens/hashes, MFA secrets, recovery-code digests, encryption keys or raw audit secrets.
3. Define whether encrypted document bytes are exportable as files or whether the export provides a manifest and authenticated download workflow.
4. Add a legal-hold model and preservation check for private FIR records and their child records before implementing deletion changes.
5. Define account closure across matter shares, advocate applications, FIR data, documents, audit events and staff security state; distinguish data subject records from append-only security/audit evidence and independent court-source records.
6. Add synthetic multi-account tests for export completeness, share revocation, FIR hold blocking, child-record handling and account closure. Keep physical purge disabled until retention rules, hold exceptions and backup expiry are approved.

**Acceptance boundary:** This audit does not modify export or deletion runtime behaviour. No live account records or production database were accessed.

## 11. Lifecycle validation checkpoint and FIR hold acceptance criteria

### 11.1 Verified CI checkpoint

The expanded-export implementation and regression assertion were validated by the Stage 5 QA workflow:
- API/export regression suite: **525 tests passed**.
- Read-only production route smoke test: passed.
- Court-data foundation checks: passed.
- Police-directory regression on the same final export-test revision: a separate run was queued/in progress at the time of this checkpoint; do not treat it as passed until its run concludes.

The 525-test run includes the new assertion that the export scope note names the omitted account-data categories and does not expose security secrets.

### 11.2 FIR legal-hold gap — do not delete until addressed

The current FIR parent-delete route removes the FIR record, attachment rows and saved brief rows, soft-deletes checklist/timeline rows, and writes audit events. It does not consult the existing matter-level `legal_holds` table. That table is keyed to cloud matter IDs and its create endpoint validates a row in `matters`; it is not currently a general-purpose hold registry for FIR records.

Required acceptance criteria for a future FIR hold implementation:
1. Introduce a separately scoped FIR hold target (or a reviewed polymorphic hold model) rather than overloading matter IDs.
2. Only authorised privacy/legal administrators may create, release or list holds; fail closed when admin authentication is absent.
3. Hold creation and release must be transactional, append-only audited, and reject invalid state transitions.
4. FIR deletion must acquire a write lock, verify record ownership, then check active holds before touching any parent or child row.
5. An active hold must return a stable `423 LEGAL_HOLD_ACTIVE` response and leave every parent/child row and audit stream unchanged except an explicit blocked-deletion audit event if policy approves recording it.
6. Release must require a reasoned note; a released hold must no longer block deletion.
7. Synthetic tests must prove owner isolation, cross-account denial, hold creation/release permissions, parent/child preservation while held, deletion after release, and audit append-only behaviour.
8. The hold must cover all FIR-derived children: encrypted attachments, saved AI briefs, timeline events and document checklist items.
9. No production migration, hold backfill or deletion is permitted until the legal scope, administrator role model and retention schedule are approved.

**Status:** documented gap; no FIR hold implementation or production data change made.
