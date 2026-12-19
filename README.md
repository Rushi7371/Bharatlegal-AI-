# BharatLegal AI

India-focused legal workflow workspace for advocates and law firms. This independent software service is not a government portal and does not replace review by a qualified advocate.

## Live application

- Production: https://bharatlegal-ai-web-production.up.railway.app/
- Court services: https://bharatlegal-ai-web-production.up.railway.app/court-services
- Workspace: https://bharatlegal-ai-web-production.up.railway.app/classic
- Mobile web app: https://bharatlegal-ai-web-production.up.railway.app/mobile
- Health: https://bharatlegal-ai-web-production.up.railway.app/api/health

## Current capabilities

- Legal drafting with structured particulars and placeholders for missing facts.
- Matter workspace, account sessions, saved cases and matter records.
- Court case, judgment, cause-list, available-date and statutory-acts integrations through the configured independent eCourtsIndia partner service.
- State, district, court-complex and court selectors.
- Document scanning, OCR/translation workflow and DOCX/PDF exports.
- English, Hindi and Marathi workflows, with optional Bhashini integration.
- Legal news, exam-learning and mobile-friendly progressive web app.

AI and provider-backed features depend on configured credentials, quotas, network access and current provider availability. A configured key alone does not prove that a provider request succeeds.

## Account registration status

Public account registration is **temporarily disabled by default** until email verification and account recovery are implemented and tested. Existing account sign-in remains available. Do not enable `BHARATLEGAL_ALLOW_UNVERIFIED_SIGNUPS=true` for public production use.

Account sessions use HTTP-only secure cookies, hashed passwords and database-backed request throttling. These controls do not replace email ownership verification, recovery workflows, operational backups or a full security review.

### Temporary event demo (guest access)

For a supervised pitch/event, set `BHARATLEGAL_EVENT_DEMO_MODE=true` on the application service in Railway. The main web app then issues each browser an isolated, random guest identity with an eight-hour session; visitors do not create an account or enter credentials. The event demo flag is off by default and must be disabled after the event.

The dashboard presents a guest-demo privacy panel. Optional AI processing, third-party court lookups, translation, cloud matter storage and private FIR storage remain off until the visitor explicitly enables the corresponding choices. Use synthetic/sample information only; do not enter real client details, privileged material or confidential documents in a public event demo. Guest records are account-isolated but are not automatically erased when the session expires; normal retention and deletion controls still apply. Staff/admin endpoints remain protected and public registration remains disabled.

## Local development

Python 3.11+ is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The app listens on port 8000 locally. Configure an AI provider key before testing generation features.

## Environment configuration

Set secrets in the deployment platform's secret-variable store. Never commit credentials.

| Variable | Purpose |
| --- | --- |
| `GEMINI_API_KEY` or `OPENAI_API_KEY` | Enables AI generation. |
| `GEMINI_MODEL` / `OPENAI_MODEL` | Optional model selection. |
| `ECOURTSINDIA_PARTNER_API_KEY` | Optional independent third-party court-data integration. |
| `ECOURTSINDIA_API_BASE_URL` | Optional partner API base URL override. |
| `BHARATLEGAL_SESSION_SECRET` | Required for account/session functionality; use a high-entropy value of at least 32 characters. |
| `BHARATLEGAL_DB_PATH` | SQLite database path. On Railway, use `/app/data/bharatlegal.sqlite3` on the persistent volume. |
| `BHARATLEGAL_ALLOW_UNVERIFIED_SIGNUPS` | Keep unset/false in production; true is only for a controlled private pilot. |
| `BHARATLEGAL_BOOTSTRAP_TOKEN` | One-time high-entropy token for creating the first owner/admin account on an empty database. Remove it from Railway after setup. |
| `BHARATLEGAL_PRIVACY_ADMIN_TOKEN` | Optional high-entropy secret (at least 32 characters) for operator-only privacy request review APIs. Configure only in Railway's secret-variable store; never commit or share it. Admin routes fail closed when unset. |
| `BHARATLEGAL_PRIVACY_ADMIN_ID` | Optional non-secret reviewer label recorded in the privacy audit trail. |
| `BHASHINI_USER_ID`, `BHASHINI_API_KEY`, `BHASHINI_PIPELINE_ID` | Bhashini user, API key and pipeline configuration. |
| `BHASHINI_INFERENCE_KEY` | Optional inference credential where required by the configured Bhashini workflow. |

### Railway persistence and account readiness

Mount a Railway volume at `/app/data` and set `BHARATLEGAL_DB_PATH=/app/data/bharatlegal.sqlite3`. The SQLite database stores user accounts, sessions and matter records; storing it on the ephemeral application filesystem risks data loss during replacement or redeployment. Back up the volume regularly. Do not run multiple independent SQLite writers across replicas.

Use `GET /api/system/storage-health` to check whether the configured database is inside the persistent mount and whether its directory is writable. A successful health response must be inspected; an attached volume alone does not prove that the application database is using it.

Public account registration remains closed until email ownership verification and recovery are implemented. For the isolated new service only, the first owner can be provisioned through the one-time bootstrap flow: generate a token with `python -c "import secrets; print(secrets.token_urlsafe(48))"`, set it as `BHARATLEGAL_BOOTSTRAP_TOKEN` in Railway, open **Sign in → First-time owner setup**, and create the owner account. The endpoint is limited to an empty database, rate-limited, compares the token in constant time, serializes concurrent first-user creation, and grants admin only to that first account. Remove `BHARATLEGAL_BOOTSTRAP_TOKEN` from Railway after setup. Do not enable unverified public sign-ups.

## Verification

Run regression tests:

```bash
python -m unittest discover -s tests -v
```

Run read-only production route checks:

```bash
python scripts/smoke_test.py
```

The smoke test checks route availability and response markers. It does not validate provider credentials, court-data correctness, legal citation accuracy or generated legal-work quality.

For the partner connection:
- `GET /api/courts/data-status` reports whether the partner key is configured.
- `GET /api/courts/provider-health` performs an authenticated provider check and returns a safe diagnostic.
- `GET /api/bhashini/status` reports Bhashini configuration status.

A healthy app endpoint does not guarantee that a third-party provider is healthy.

## Legal and data-use safeguards

- Verify statutes, amendments, rules, case status, orders and filing requirements against the relevant official court or government source before relying on them.
- Treat AI analysis and drafts as working material for professional review, not as legal advice or filing-ready documents.
- Do not upload confidential client material unless you have authority and have assessed the deployment's privacy, access, retention and security controls.
- Partner-supplied court directory data is independent third-party data, not a Government of India API.
- Preserve source attribution and uncertainty. Never invent case citations, facts, orders or statutory provisions.


## Privacy centre and DPDP implementation status

- Open `/privacy` in the application to read the current privacy notice, view and record purpose preferences, and submit access, correction, erasure or grievance requests.
- The privacy APIs are account-authenticated for user-specific settings and requests. The public notice is available at `GET /api/privacy/notice`.
- User preferences and request submissions are stored in the same SQLite account database as account/matter records. Confirm persistent-volume health and backups before production use.
- Request submission records a request for operator review; it does not automatically export, correct or erase data. Erasure must be assessed against applicable retention duties, legal holds, security needs and backup handling.
- AI chat, drafting, uploaded-document analysis, exam content generation and scan translation now require a signed-in account and an affirmative, current-version `ai_processing` preference before model calls. Missing or outdated consent fails closed with HTTP 403.
- Cloud matter/saved-case reads and writes require the `cloud_matter_storage` preference. Court-data routes require `third_party_court_data`; BHASHINI translation/speech routes require `optional_translation`. Provider status endpoints remain available without processing consent.
- These gates control future requests at the application boundary; they cannot recall data already sent to a provider or control provider-side retention. Public routes that call AI now require account sign-in; public registration remains disabled.
- Purpose preferences are enforced for the AI, cloud matter, court-data and BHASHINI routes listed above. Analytics, application logs, backups and provider-side retention still require separate controls.
- Signed-in users can download an account-scoped JSON export of account details, stored matters, privacy preferences and privacy request history from the Privacy Centre. The export excludes third-party copies, transient logs and backups.
- Operator review console: `/privacy-admin`. It includes an incident register and retention inventory. Incident APIs: `POST/GET /api/privacy/admin/incidents`, `PATCH /api/privacy/admin/incidents/{incident_id}`, and `GET /api/privacy/admin/incidents/{incident_id}/audit`. Retention APIs: `GET /api/privacy/admin/retention-inventory` and `PUT /api/privacy/admin/retention-inventory/{category}`. Retention periods are recorded as reviewed policy metadata only; this release does not automatically delete data or submit breach notifications. Its APIs are `GET /api/privacy/admin/requests`, `PATCH /api/privacy/admin/requests/{request_id}` and `GET /api/privacy/admin/requests/{request_id}/audit`. They require the `X-BharatLegal-Admin-Token` header matching `BHARATLEGAL_PRIVACY_ADMIN_TOKEN`; the token is never stored in source.
- Request statuses follow `received → verified → in_review → resolved/rejected`; terminal states cannot be reopened. Resolution/rejection requires a written note. Audit events are protected against update/delete at the SQLite layer. The workflow records administrative review but does not automatically perform corrections or erasures.
- Before public launch, the operator must complete its legal identity and privacy contact, purpose-specific lawful-basis assessment, clear notices, retention schedule, processor contracts, transfer assessment, operational request-handling process, breach-response process and independent legal/security review.
- Do not describe the service as DPDP-compliant or certified on the basis of this initial module.

## Product direction

The initial focus is advocates and small/mid-sized law firms. Priorities are source-grounded research, dependable matter-document workflows, confidentiality, citation correctness and validation with practicing advocates. See [docs/PRODUCT_PLAN.md](docs/PRODUCT_PLAN.md) and [docs/GTM_ROADMAP.md](docs/GTM_ROADMAP.md).


## Encrypted matter document vault (operator-configured)
- Authenticated users with current cloud matter-storage consent can upload PDF, DOCX, TXT, PNG and JPEG files to a matter, list them, download them, and request soft deletion.
- Files are encrypted before being stored as database blobs using Fernet authenticated encryption. Each upload records a SHA-256 integrity digest; downloads verify it before returning bytes.
- Configure `BHARATLEGAL_DOCUMENT_ENCRYPTION_KEY` in the hosting secret store using a securely generated Fernet key. The vault fails closed with HTTP 503 when the key is missing or invalid. Never commit or paste the key into chat.
- Keep the key backed up securely and stable. Rotating or losing it without a migration plan makes existing encrypted files unreadable. Key rotation is not automated.
- Soft deletion immediately blocks normal listing and download, but encrypted bytes remain in the database. Physical purge, legal holds, backup expiry and retention automation are not yet implemented.
- This is an engineering control, not a DPDP compliance certification or a substitute for independent security review.


### Legal-hold preservation
- Privacy administrators can place/release a matter-level legal hold through `/api/privacy/admin/legal-holds`. An active hold blocks document soft deletion (HTTP 423); create/release events are append-only audited.
- This control currently protects document soft-delete only, not matter deletion, third-party copies or backups. It is not a complete legal-hold/e-discovery system.
