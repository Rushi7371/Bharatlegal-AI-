# BharatLegal AI — Privacy Centre Implementation

Last updated: 30 November 2026

## Implemented in this release

- Public privacy notice at `GET /api/privacy/notice` and a responsive `/privacy` page.
- Account-authenticated privacy dashboard at `GET /api/privacy/dashboard`.
- Versioned purpose-preference records at `PUT /api/privacy/consents`.
- Authenticated request intake at `POST /api/privacy/requests` for access, correction, erasure and grievance.
- Request history visible to the account that submitted it.
- No raw matter contents are included in the dashboard response.
- Optional preference records and request records are scoped by user ID and protected by the existing account session.

## Retention and incident operations (new)

- The operator console exposes a retention inventory at `GET /api/privacy/admin/retention-inventory` and allows reviewed category policies to be recorded with `PUT /api/privacy/admin/retention-inventory/{category}`. Initial categories include account/session data, matters, privacy requests, audit events, incidents, application logs, provider copies and backups. Categories without a recorded policy remain explicitly `not_configured`.
- A retention period entry is governance metadata only. It does not schedule or execute deletion. Legal holds, statutory/contractual retention, backup expiry, provider-side erasure, WAL/replica handling and deletion evidence require separately designed and tested controls. Do not enter a period until counsel/operator review has approved it.
- The incident register supports `POST /api/privacy/admin/incidents`, `GET /api/privacy/admin/incidents`, `PATCH /api/privacy/admin/incidents/{incident_id}` and `GET /api/privacy/admin/incidents/{incident_id}/audit`. The status flow is `open → triaged → contained → assessed → closed`; each transition appends an immutable audit event. It records a notification decision but does not send regulatory or user notifications.

## Important implementation limits

This is a product foundation, not a legal opinion, certification or complete DPDP compliance programme.

1. Purpose preferences are enforced at the application boundary for AI chat/drafting/document analysis/exam generation/scan translation, cloud matter and saved-case operations, eCourtsIndia court-data routes, and BHASHINI translation/speech routes. Other paths such as analytics, application logs, backups and provider-side retention still require separate controls.
2. A submitted access request is not yet an automatic data export. A correction request is not an automatic edit. An erasure request is not an automatic deletion. The operator must verify the requester, assess scope and retention grounds, act, and record completion.
3. The current notice uses a generic operator label and optional environment-configured privacy contact. The operator's full legal identity, working privacy contact and grievance route must be populated before launch.
4. Retention periods are not yet configured. Matter data, prompts, logs, provider records, backups and security records need separate retention analysis.
5. Vendor/processor contracts, security assessments, transfer restrictions and subprocessor details must be verified for Railway and each AI, court-data, translation and email provider actually used.
6. The incident register is an internal tracking workflow only; it does not determine legal reportability, calculate statutory deadlines or submit notifications. A qualified incident lead and counsel must assess the applicable legal requirements and current commencement rules.
7. Consent is not necessarily the correct legal basis for every processing activity. Counsel must map each purpose to the applicable legal basis and notice requirements.

## Processing gates now enforced

- AI-powered endpoints require an authenticated account and a current-version affirmative `ai_processing` preference before the request reaches the model provider.
- Cloud matter and saved-case reads/writes require `cloud_matter_storage`.
- eCourtsIndia third-party court-data routes require `third_party_court_data`.
- BHASHINI translate, text-to-speech and speech-to-text routes require `optional_translation`.
- A missing preference or a preference saved against an older notice version fails closed with HTTP 403. Provider status endpoints remain public because they do not send user content for processing.
- Scan translation job IDs are bound to the authenticated uploading account; another account receives a not-found response instead of the OCR/translation result.
- Withdrawal affects future application requests. It cannot recall content already transmitted, erase provider-side copies or control provider retention policies.

- An authenticated `GET /api/privacy/export` endpoint and Privacy Centre download button provide an account-scoped JSON export of account metadata, matter records, preferences and privacy requests. Provider-held copies, transient logs and backups are outside the export scope and require separate procedures.
- Operator review endpoints: `GET /api/privacy/admin/requests`, `PATCH /api/privacy/admin/requests/{request_id}`, and `GET /api/privacy/admin/requests/{request_id}/audit`. They require a constant-time-checked `X-BharatLegal-Admin-Token` matching `BHARATLEGAL_PRIVACY_ADMIN_TOKEN` (minimum 32 characters); absent/mismatched configuration returns HTTP 401. Reviewer label comes from `BHARATLEGAL_PRIVACY_ADMIN_ID`, not from request input.
- Request status transitions are constrained: `received → verified → in_review → resolved/rejected`; closed requests are terminal. Resolution/rejection requires a substantive note. The database stores reviewer, due date and resolution note. Each transition appends an audit event, and SQLite triggers reject update/delete attempts against the audit table.
- The administrator workflow is a record-keeping and review control only. It does not itself verify identity, complete data access, change data, erase matter records, purge backups or contact processors. Those actions need an operator procedure and evidence.

## Operational handling procedure still required

- Verify identity through a secure authenticated account process before disclosing or changing personal data.
- Track each request with a reviewer, due date, status, action taken, exceptions and response evidence. Configure the admin token only in the hosting secret manager; restrict access to authorised operators and rotate it if exposed.
- For erasure, check active matters, legal holds, statutory/contractual retention, backups and third-party copies before acting.
- Apply approved corrections at the authoritative source and propagate them to downstream processors where required.
- Document when a request is refused or limited and communicate the reason and applicable review route.
- Maintain a breach triage, containment, evidence preservation, assessment and notification playbook.
- Review role-based access, audit access to sensitive records, encryption, backup restore and vendor access.

## Verification

Run:

```bash
python -m unittest tests.test_privacy -v
python -m unittest discover -s tests -v
```

Manual checks:
- Open `/privacy` while signed out: public notice should render; user-specific settings and request intake should ask for sign-in.
- Sign in and save/withdraw an optional purpose preference.
- Confirm one account cannot view another account's preferences or requests.
- Submit a test request and confirm it appears only in that account's request history.
- With `BHARATLEGAL_PRIVACY_ADMIN_TOKEN` unset, verify admin routes return HTTP 401; with an incorrect token, verify the same. With a correct token, test the allowed state transitions and verify audit records cannot be updated or deleted.
- Confirm the production database is on the persistent volume and backups are restorable.

## Release policy

Keep public account registration disabled until email verification, password recovery, privacy request operations, security review, retention controls and production monitoring are completed. Never claim DPDP compliance solely because the privacy page and APIs exist.


## Legal-hold preservation controls

- An authenticated privacy administrator can create a legal hold against an existing matter using `POST /api/privacy/admin/legal-holds` with `matter_id`, a reason and an optional reference.
- `GET /api/privacy/admin/legal-holds` lists active holds by default; pass `status=released` or `status=all` to review other records.
- A hold blocks the matter owner's normal document soft-delete endpoint with HTTP 423 and code `LEGAL_HOLD_ACTIVE`.
- An authorised administrator can release an active hold using `POST /api/privacy/admin/legal-holds/{hold_id}/release` with a substantive release note. Every create/release action is recorded in an append-only audit table.
- Holds are matter-scoped and apply to documents already uploaded to that matter. They do not stop a matter record being deleted by the separate matter-delete API yet; do not use that API as a records-disposal process.
- This is a preservation control, not legal advice or a full e-discovery/legal-hold system. It does not automatically notify custodians, suspend provider-side deletion, or preserve external copies/backups. An operator must verify scope, authority, release conditions and downstream preservation.
