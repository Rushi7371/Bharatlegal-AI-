# Editorial Chamber integration map — repository-verified

This document corrects the API mapping in the Stitch handoff. The proposed endpoints in the original design handoff must not be assumed to exist.

## Repository facts checked on the `main` branch

The application is FastAPI (`app/main.py`) with a current static HTML application. Existing account routes are present:
- `POST /api/account/register`
- `POST /api/account/login`
- `GET /api/account/me`
- `POST /api/account/logout`

Cloud matter routes found:
- `GET /api/matters`
- `PUT /api/matters/{matter_id}`
- `DELETE /api/matters/{matter_id}`
- `POST /api/matters/{matter_id}/documents`
- `GET /api/matters/{matter_id}/documents`

No `POST /api/matters` route was found in the inspected route declarations. The Stitch "New Matter" create action must not be wired to a guessed endpoint.

AI routes found:
- `POST /api/chat` — assistant/chat workflow
- `POST /api/analyze` — uploaded document analysis (multipart)
- `POST /api/draft` — legal draft generation
- `POST /api/draft/export/docx`
- `POST /api/draft/export/pdf`

Document OCR/translation routes found:
- `POST /api/scan/translate` — multipart upload; starts translation job
- `GET /api/scan/jobs/{job_id}` — job status/result
- `POST /api/scan/export/docx`
- `POST /api/scan/export/pdf`

eCourts provider routes found:
- `GET /api/courts/structure/status`
- `GET /api/courts/structure/states`
- `GET /api/courts/structure/districts?state=...`
- `GET /api/courts/structure/complexes?state=...&district_code=...`
- `GET /api/courts/structure/courts?state=...&district_code=...&complex_code=...`
- `GET /api/courts/causelist` — date/court/search filters
- `GET /api/courts/available-dates`
- `GET /api/courts/judgments/search`
- `GET /api/courts/case/{cnr}/order-ai/{filename}`
- `GET /api/courts/case/{cnr}/order-md/{filename}`
- `GET /api/saved-cases`, `PUT /api/saved-cases/{cnr}`, `DELETE /api/saved-cases/{cnr}`

Exam routes found:
- `POST /api/exams/lesson`
- `POST /api/exams/questions`
- `POST /api/exams/translate`

Other useful existing routes:
- `GET /api/maharashtra/sources`
- `GET /api/maharashtra/sources/health`
- `GET /api/health`

## Screen-to-backend plan

| Stitch workspace | Verified backend binding | Important gap / guardrail |
|---|---|---|
| Main dashboard | `GET /api/matters`, `GET /api/saved-cases`, `GET /api/courts/causelist` | Do not invent matter-create endpoint; inspect matter schema and add a tested route if required. |
| AI legal research | `POST /api/chat`; `GET /api/courts/judgments/search`; `GET /api/maharashtra/sources` | The proposed `/api/research/query` and `/api/statutes/bridge` were not found. Clearly label AI-generated synthesis and independently verify authorities. |
| Drafting studio | `POST /api/draft`; `POST /api/draft/export/docx`; `POST /api/draft/export/pdf` | Proposed `/api/drafts/:id` CRUD and AI-review endpoints were not found. Existing `/api/draft/requirements` supplies an intake checklist. |
| Document OCR / analysis | `POST /api/analyze`; `POST /api/scan/translate`; `GET /api/scan/jobs/{job_id}` | Proposed `/api/ocr/upload` and `/api/ocr/jobs/:id` do not match existing routes. |
| eCourts management | `/api/courts/*` and `/api/saved-cases` routes above | Provider status must be checked; eCourtsIndia partner API is an independent third party, not an official Government API. |
| Client management | No dedicated `/api/clients` or billing/fee-memo route found in inspected declarations | UI must remain a non-persistent preview until a secured client and billing data model/API is designed. Never present illustrative client data as live. |
| Marathi translation | `POST /api/scan/translate`, `POST /api/exams/translate` | No general `POST /api/translate` route found. Reuse supported workflows only; don't promise generic translation until implemented. |
| Exam preparation | `POST /api/exams/lesson`, `POST /api/exams/questions`, `POST /api/exams/translate` | No `GET /api/exam/questions` or `POST /api/exam/attempts` route found. Question attempt persistence needs a designed endpoint. |

## Implementation constraints

1. Retain the current FastAPI backend, authentication, database, static application and all existing route behavior.
2. Treat the 16 Stitch HTML pages as design references, not production React source. The export contains no compiled TSX, Tailwind config or shared component sheets.
3. Keep sample names, docket rows, cause-list entries, client records, case histories, MCQ scores and OCR results explicitly marked as sample until loaded from a real API.
4. Require authenticated access for private matters, documents, client records and saved cases. Do not place API keys in browser code.
5. Add CSRF/session protections and authorization checks before enabling writes; test user isolation.
6. Add accessibility, mobile layout, error/loading/empty states, and regression tests before changing the production landing page.

## Current implementation state

- Added a scoped CSS token layer in `static/editorial-preview/editorial-chamber.css`. It is opt-in under `.bl-editorial` and does not alter the existing app by itself.
- This is groundwork, not a claim that the Stitch screens have been integrated or deployed.


## Browser response security headers added

The FastAPI application now adds baseline response headers: MIME sniffing protection, clickjacking protection, a restrictive referrer policy, and disabled camera/microphone/geolocation permissions. HSTS is emitted only when the ASGI request scheme is HTTPS. A regression test checks the baseline headers on the health endpoint.

These headers are defense-in-depth; they do not replace authentication/authorization testing, a tailored Content Security Policy, TLS/proxy verification, or a security review. A cookie-session CSRF guard now rejects unsafe `/api/*` requests carrying the session cookie unless the `Origin` (or fallback `Referer`) host matches the request host. This protects browser cookie-authenticated writes against cross-origin form submissions and origin-less requests. Non-cookie API clients are not affected. Unit coverage now exercises cross-origin and missing-origin rejection, valid same-origin Origin and Referer fallback, invalid-Origin precedence, POST/PUT/PATCH/DELETE protection, safe reads, non-API route scope, and unaffected non-cookie API clients. Reverse-proxy and browser integration testing is still required before release. The preview uses inline scripts and styles, so a CSP must be designed and tested before enforcement rather than added as a breaking default.

## Production backup blocker

The production Railway volume is mounted at `/app/data`, but the workspace currently has no volume backups or backup schedule. Railway reports that manual backups and scheduled backups require a Pro workspace; the attempted pre-release backup was refused and did not change production. Do not deploy data-affecting changes until the owner enables an eligible backup plan or establishes and verifies an independent encrypted backup/export and restore procedure. A backup is not considered complete until a restore has been tested against a separate environment.

## Preview QA added

A standard-library static contract test is now included at `tests/test_editorial_preview_contract.py`.

Run it from the repository root:

```bash
python -m unittest discover -s tests -p 'test_*.py'
```

The checks cover the preview's isolation links, mobile breakpoint and keyboard focus styling, English/Marathi toggle, verified same-origin API paths and response envelopes, and the distinction between detecting an AI provider key and proving a live inference call. These are static contract checks only; they do not replace browser/device testing, authenticated multi-user tests, live provider verification, or a production deployment smoke test. They also verify that each of the eight connected workspace pages exposes polite live status announcements and that every explicitly associated form label targets an existing element ID.

The preview now has a working English/Marathi toggle. AI status wording deliberately reports key presence only: `/api/health` checks environment configuration, not whether a paid provider request succeeds.


## Connected research workspace added

- New isolated page: `/editorial-preview/research-workspace.html`
- Dashboard entry: **AI legal research**
- Uses the verified `POST /api/chat` contract with `message`, `practice_area`, and `language`.
- Uses same-origin credentials; no provider key is exposed in browser code.
- Handles unauthenticated requests and the existing `PRIVACY_CONSENT_REQUIRED` response by directing the user to the privacy page.
- Renders the returned answer as text, not injected HTML. It does not manufacture citations or case-law results.
- Includes English, Marathi and Hindi response-language choices, a criminal-law applicable-date reminder, and official-source starting links.

This is a connected UI against the existing chat endpoint, not a new legal research retrieval engine. The current `/api/chat` implementation returns an AI answer and does not itself return verified case citations or a sourced research bundle. Browser/device testing and a live authenticated consent-path test remain necessary.


## Connected OCR and translation workspace added

- New isolated page: `/editorial-preview/scan-translate-workspace.html`
- Dashboard entry: **OCR & Marathi translation**
- Uploads a user-selected file as multipart `file`, `source_language`, and `target_language` to the existing `POST /api/scan/translate`.
- Polls the authenticated user's `GET /api/scan/jobs/{job_id}` until completion or error; the UI does not invent OCR or translation results.
- Displays the returned `extracted_text` and `translated_text` in editable fields.
- Exports the reviewed translated text through the existing `POST /api/scan/export/docx` and `POST /api/scan/export/pdf` JSON contract.
- Enforces the server's 15 MB limit in the UI as an early check; server validation remains authoritative.

The scanner job store is process-local and jobs expire. The UI therefore explains that a job may expire and the document may need to be uploaded again. It requires a signed-in session and the existing AI-processing privacy consent. The page has not been browser-tested against a live configured OCR/translation provider.


## Connected legal drafting workspace added

- New isolated page: `/editorial-preview/drafting-workspace.html`
- Dashboard entry: **Legal drafting studio**
- Sends `document_type`, `facts`, `jurisdiction`, `tone`, `language`, and an empty structured `particulars` object to the verified `POST /api/draft` contract.
- Handles sign-in and the existing AI-processing privacy-consent requirement.
- Allows editing the returned draft in the browser; this preview does not silently save it to a matter or claim persistence.
- Exports edited text through `POST /api/draft/export/docx` or `POST /api/draft/export/pdf`.

The UI explicitly labels output as a working draft, not filing-ready. PDF export of Marathi/Hindi content depends on a suitable Devanagari font installed on the server; the existing backend may reject PDF export when that font is unavailable. DOCX is offered as the alternative.


## Connected eCourts case desk added

- New isolated page: `/editorial-preview/ecourts-workspace.html`
- Dashboard entry: **eCourts case desk**
- CNR detail lookup: `GET /api/courts/case/{cnr}`
- Case search: `GET /api/courts/search`
- Cause-list search: `GET /api/courts/causelist`
- Court directory cascade: states → districts → court complexes → courts, using the four verified `/api/courts/structure/*` endpoints.
- Saved cases: `GET /api/saved-cases`, `PUT /api/saved-cases/{cnr}`, and `DELETE /api/saved-cases/{cnr}`.
- Provider configuration status is read from `GET /api/courts/structure/status`.

The UI renders provider-returned JSON as text and does not manufacture case records. The court-directory selector tolerates several common list-envelope shapes, but the provider's live response schema still needs verification against a configured account. Search and cause-list response rows are displayed as raw structured records until a stable live schema is confirmed. The source backend explicitly identifies the eCourtsIndia partner as an independent third-party service, not an official Government of India API; the UI links users to the official eCourts portal for verification. Partner usage may incur charges. Live calls, CNR lookups, directory cascading, and saved-case account flows have not yet been exercised against production credentials.


## Connected Legal Exam Academy added

- New isolated page: `/editorial-preview/exam-academy.html`
- Dashboard entry: **JMFC & AIBE exam academy**
- Lesson generation uses `POST /api/exams/lesson` with the exact `exam`, `subject`, and `language` request fields.
- Practice generation uses `POST /api/exams/questions` with `exam`, `language`, `batch`, `topic`, and explicit per-use `guest_consent`.
- JMFC topic selector matches the backend allowlist exactly; it is disabled for other exam types.
- Practice UI validates the ten-question response, renders four-option MCQs, grades against the returned zero-based answer key, reveals explanations and supports a next-batch number.
- Lesson and question generation support English, Marathi and Hindi through the existing backend prompt-language handling.

The backend exposes `POST /api/exams/translate` for JSON payload translation; the current page requests the selected language directly from the generation endpoints rather than running a redundant second translation call. Guest practice consent is explicit and per request. This interface does not store attempts or progress as an account record because no exam-attempt persistence endpoint was found in the inspected backend. It does not claim official syllabus coverage or past-paper provenance.


## Matter & Document Desk added

- Isolated route: `/editorial-preview/matter-document-desk.html`; linked from the preview dashboard.
- Matter listing and persistence use existing `GET /api/matters` and `PUT /api/matters/{matter_id}`. The frontend creates stable browser-generated matter IDs and stores structured client/party, title, court/forum, case number, status, next hearing and notes fields inside the existing `data` object.
- Matter deletion uses existing `DELETE /api/matters/{matter_id}`.
- Document upload/list/download/removal use existing `POST/GET /api/matters/{matter_id}/documents`, `GET /api/documents/{document_id}/download`, and `DELETE /api/documents/{document_id}`.
- Upload UI enforces the backend's 12 MB maximum and PDF, DOCX, TXT, PNG, JPEG extension allowlist. It surfaces API errors, including legal-hold deletion blocks.
- Existing backend consent enforcement remains authoritative. The user must be signed in and have the cloud matter-storage purpose enabled; the preview does not bypass consent.
- The document deletion route is a soft delete; encrypted bytes can remain pending retention controls. The interface explains this.
- No client CRM contact directory, billing, fee-memo, invoice, payment collection or calendar integration is claimed: those API routes were not found in the inspected backend. No backend routes or database schema were changed for this UI.


## FIR & Criminal Case Register added

- Isolated route: `/editorial-preview/fir-register.html`; linked from the preview dashboard.
- Creates records through `POST /api/police-fir/records` using the backend's exact `jurisdiction`, `district`, `police_station`, `fir_number`, `year`, `incident_date`, `acts_sections`, `allegation_summary`, `source_name`, `source_reference`, and `access_basis` fields.
- Searches through `GET /api/police-fir/records` with the existing `q`, `jurisdiction`, `district`, and `year` filters.
- Deletion uses `DELETE /api/police-fir/records/{record_id}`; the confirmation explicitly warns that related FIR documents, briefs and timeline/checklist data are also removed by the backend workflow. Audit events remain.
- Access history uses `GET /api/police-fir/records/{record_id}/audit`. The backend also logs record views during search.
- The backend's `police_fir_storage` purpose gate is authoritative. This UI does not create, infer or bypass consent. Users must enable the purpose in account privacy settings; API errors are surfaced.
- The form requires source name and access/retention basis. The interface warns that FIR contents are allegations, not proof of guilt, and discourages unnecessary sensitive data.
- This is a private user-entered register, not a police records search or official FIR verification service. No backend routes or database schema were changed for this UI.


## FIR Case File: attachments, timeline and checklist

The FIR Register now includes an expandable case-file workspace per saved record:

- Attachments: upload, list, download and remove through the existing `/api/police-fir/records/{record_id}/documents` endpoints. The UI enforces the 12 MB size limit and accepted file extensions; the backend additionally validates file signatures and encrypts attachment bytes.
- Timeline: add and list events through `POST/GET /api/police-fir/records/{record_id}/timeline`. Events may be linked to an attachment. A non-empty verification note marks the event `user_confirmed`; otherwise it remains `needs_review`. The UI displays this distinction.
- Checklist: create, list, update and remove user-managed items through the existing `/api/police-fir/records/{record_id}/checklist` routes. Supported states are `required`, `received`, `missing`, and `not_applicable`; optional attachment linkage is supported.
- The UI does not auto-extract chronology or represent checklist items as statutory requirements. Timeline extraction candidates remain subject to source review and checklist applicability depends on case stage and advocate review.
- Every route remains behind the backend's `police_fir_storage` purpose gate. No backend code or schema was changed.


## FIR AI document review and saved briefs

- The case-file workspace analyses a selected saved attachment through the existing multipart `POST /api/analyze` endpoint.
- Before submitting, the browser retrieves the encrypted attachment through its authenticated download route and sends the same bytes with `save_record_id` and `source_document_id`. The backend verifies the upload SHA-256 against the selected active attachment; a mismatch is rejected.
- The request includes the user's review question and one of the supported languages: English, Marathi or Hindi. The backend enforces both AI-processing consent and the separate police FIR storage purpose when saving.
- Saved analyses are listed from `GET /api/police-fir/records/{record_id}/briefs`. The UI shows source filename, creation time, language metadata and the saved analysis text.
- The UI surfaces truncation, omitted PDF pages and OCR-attempt notices. It does not treat extracted dates or allegations as established facts. The analysis itself instructs the model to distinguish document statements, allegations, admissions, denials and interpretation, and to include source page/paragraph references.
- This is connected to existing backend routes; no new backend endpoint or database schema was added. Authenticated provider execution, OCR runtime support and browser/device behavior still require live testing.


## Client Chamber — matter-backed directory

- New isolated route: `/editorial-preview/client-chamber.html`; linked from the preview dashboard.
- Reads the authenticated `GET /api/matters` response and derives a client directory only from actual non-empty `client` fields in each matter's `data` object (with the existing top-level fallback used by the Matter Desk).
- Selecting a client shows only the associated saved matter titles, forums, case numbers, statuses and next hearing/deadline values returned by the service. It does not invent contacts, GSTINs, retainers, or client profiles.
- Includes a local indicative fee calculator with configurable fee, expenses and illustrative tax rate. It does not save a fee memo, issue a tax invoice, determine GST applicability or represent an authoritative tax calculation.
- The backend currently has no dedicated client CRM, fee memo, invoice or payment APIs. The page explicitly documents this gap and does not call the proposed but absent `/api/clients` or `/api/billing/fee-memo` endpoints.
- The directory inherits the existing sign-in and cloud matter-storage consent requirements. The calculator runs locally and does not persist values.


## FIR timeline candidate extraction and source confirmation

- Added an action that calls the existing `POST /api/police-fir/records/{record_id}/timeline/extract` endpoint. The backend copies date candidates from saved briefs only; it does not run a new AI inference.
- Candidate events are explicitly left as `needs_review`. The UI does not label them as verified chronology.
- Each unconfirmed timeline event now has a source-verification action. It requires a user note and calls the existing `POST /api/police-fir/records/{record_id}/timeline/{event_id}/confirm` route. The backend requires a verification note of 8–1,000 characters and records an audit event.
- Confirmed events are displayed separately from review candidates. Users must check the original document before confirming dates.


## Automated preview validation

- Added `.github/workflows/editorial-preview-contract.yml`, triggered by pushes to the development branch, relevant pull-request changes, and manual dispatch.
- CI runs the isolated Python static contract suite and validates inline JavaScript syntax for every top-level HTML page in `static/editorial-preview/` using Node.js.
- These checks are intentionally static. They do not replace browser/device testing, authenticated API integration tests, OCR/provider verification, security review or production smoke tests.
- The latest development-branch run passes the Editorial Chamber contract suite, Stage 5 API/export regression suite, court-data foundation checks and police-directory regression suite. BHASHINI diagnostics assertions were tightened to distinguish explanatory status text from secret credential values and to validate the router's actual registered path.

## Shared mobile usability hardening

The opt-in Editorial Chamber stylesheet now adds cross-workspace mobile safeguards without changing the production application's global styles:
- 16px form-control text on narrow screens to avoid mobile browser auto-zoom on focus.
- Minimum 44px input/select/textarea height and 42px button targets for touch use.
- Horizontal overflow containment and safe wrapping for long legal text, code, and headings.
- Responsive overflow handling for wide tables and preformatted provider responses.
- Strong visible keyboard focus and reduced-motion support.

These are shared CSS-level safeguards, not a substitute for device/browser visual QA. The original Stitch mobile HTML screens remain design references and are not represented as imported production components.


## Release readiness and production boundary

- Development branch: `ui/editorial-charm-handoff`. The Editorial Chamber is intentionally isolated under `static/editorial-preview/`; it is not part of the production `main` deployment until reviewed and merged.
- Production inspection on 2026-12-15 confirmed the Railway service is live on `main`, the latest deployment is successful, no staged Railway changes are pending, and the persistent user-data volume is mounted at `/app/data`.
- Railway's internal smoke traffic returned HTTP 200 for `/`, `/classic`, `/scanner`, `/news`, `/exams`, `/api/health`, `/api/system/storage-health`, `/api/bhashini/status`, and `/api/courts/data-status`. This is platform-observed smoke evidence, not an independent external browser test or authenticated workflow test.
- No volume backups or automatic backup schedules were present at inspection. The production volume contains persistent user data; arrange and verify a backup policy in Railway before a production release. This branch does not create backups or alter production infrastructure.
- Release gate: review the draft change set, complete browser/device checks at mobile and desktop widths, test authenticated workflows with non-production accounts, verify actual OCR/translation and court-provider credentials, review privacy/consent behavior, and confirm a recoverable volume backup before merging/deploying.
- Rollback: retain the current known-good `main` deployment and its volume. If a merged release fails, roll back the service deployment in Railway to the prior successful `main` deployment; do not restore a volume backup unless data recovery is required, because a volume restore replaces the active volume and can discard later writes.
