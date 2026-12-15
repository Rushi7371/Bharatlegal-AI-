# BharatLegal AI — Repository Audit & Implementation Plan v1.0

**Audit date:** 15 December 2026  
**Repository:** Rushi7371/Bharatlegal-AI-  
**Branch inspected:** main  
**Working branch:** architecture/master-v1  
**Scope:** Read-only source inspection of selected files. No production credentials, live provider calls, destructive tests, penetration tests or production writes were used.

## 1. Executive summary

This is an existing FastAPI legal workflow application with a substantial feature surface. The correct strategy is incremental modernization, not a rewrite.

The inspected README describes legal drafting, matter workspaces, court-data partner integrations, court selectors, OCR/translation workflows, PDF/DOCX exports, English/Hindi/Marathi workflows, legal news, exam learning, a mobile-friendly PWA, account sessions, privacy controls, an encrypted matter document vault and legal-hold controls.

The main architectural concerns visible in the inspected files are a broad application entry point, a large static frontend, SQLite-backed account/matter persistence and several provider/integration capabilities whose live operation must be verified separately.

## 2. Repository metadata

- Repository: https://github.com/Rushi7371/Bharatlegal-AI-
- Default branch: main
- Visibility: public
- GitHub-reported repository size: approximately 2.4 MB
- Selected files were fetched from the default branch.
- Architecture documents are being prepared on a separate branch; this documentation commit does not initiate a production deployment.

## 3. Files inspected

| File | Evidence obtained |
|---|---|
| README.md | Product features, production URLs, environment variables, account gate, persistence, privacy and vault limitations |
| requirements.txt | FastAPI, OpenAI, Gemini, OCR, PDF/DOCX, translation and cryptography dependencies |
| app/main.py, opening section | FastAPI v0.3.0 entry point, broad imports and SQLite configuration |
| static/index.html | Large static frontend with substantial markup and JavaScript |
| app/bhashini.py | Server-side Bhashini adapter and configuration/enablement gates |
| app/matter_sharing.py | Account-scoped sharing, viewer/editor roles and append-only audit |
| railway.json | Dockerfile build, Uvicorn start command and /api/health health check |
| Dockerfile | Python 3.12 slim image, Tesseract language packs, CPU PyTorch and dependencies |
| scripts/smoke_test.py | Six read-only route/marker checks |
| docs/PRODUCT_PLAN.md | Advocate/law-firm initial wedge and product validation principles |
| docs/GTM_ROADMAP.md | Existing release gates, roadmap and documented baseline limitations |

The complete repository tree and tests directory were not inventoried in this first pass. The test suite has not been executed.

## 4. Confirmed source-level observations

### Application and frontend
- FastAPI app metadata reports version 0.3.0.
- app/main.py imports many domain-specific Maharashtra police/source modules and imports Bhashini and newsroom routers.
- static/index.html is a large single-file frontend.
- README advertises production, court-services, classic workspace, mobile and health routes.
- This is a candidate for gradual router/service/template separation with route compatibility tests.

### Data and identity
- README documents SQLite storage configured by BHARATLEGAL_DB_PATH.
- Railway persistence requires a volume mounted at /app/data and the database path set to /app/data/bharatlegal.sqlite3.
- README warns against multiple independent SQLite writers across replicas.
- Account sessions use HTTP-only secure cookies, hashed passwords and database-backed request throttling.
- Public registration is disabled by default pending email verification, recovery and abuse controls.
- Matter sharing uses viewer/editor roles and append-only audit triggers.

### Privacy and documents
- README documents purpose-specific consent gates for AI processing, cloud matter storage, third-party court data and optional translation.
- Privacy request submission records an operator-review request; it does not automatically execute erasure or correction.
- The document vault encrypts files before database storage, verifies SHA-256 integrity on download and fails closed if the Fernet key is missing/invalid.
- Physical purge, retention automation and automated key rotation are documented as not yet implemented.
- Legal hold currently protects document soft-delete only; README says this is not a complete e-discovery/legal-hold system.

### AI, legal research and translation
- requirements.txt includes OpenAI and Google Gemini SDKs, OCR/PDF/DOCX and translation packages.
- README warns that configured environment variable presence does not prove successful model calls.
- docs/PRODUCT_PLAN.md identifies source-grounded research and drafting as the initial paid wedge.
- docs/GTM_ROADMAP.md says the application does not yet have a searchable, versioned, indexed legal corpus or case-law database.
- app/bhashini.py requires BHASHINI_USER_ID, BHASHINI_API_KEY and BHASHINI_PIPELINE_ID. Translation/speech routes are additionally gated by BHASHINI_ENABLED=true.
- The inspected Bhashini adapter supports English, Hindi and Marathi language codes.
- Actual Bhashini credentials, pipeline permissions, quota and live inference were not tested.

### Court data
- README describes an independent eCourtsIndia partner service and explicitly says partner-supplied data is not a Government of India API.
- Court data requires configured partner credentials and relevant consent.
- Provider status and authenticated provider health are separate checks.
- No live provider request or data correctness check was performed.

### Deployment and testing
- Railway configuration builds with Dockerfile, starts Uvicorn and uses /api/health as its health check.
- Dockerfile installs Tesseract English, Hindi and Marathi language packs and CPU-only PyTorch.
- scripts/smoke_test.py checks six public routes: /, /classic, /scanner, /news, /exams and /api/health.
- The smoke test is read-only and does not verify paid AI calls, court-data correctness, legal citations or generated legal-work quality.
- Production was not contacted during this source audit. Runtime availability and current deployed commit SHA remain unverified.

## 5. Risk register

| Priority | Finding | Risk | Required action |
|---|---|---|---|
| P0 | Runtime and release SHA not verified | Production may differ from source | Run read-only smoke tests and reconcile deployed commit |
| P0 | Persistent SQLite configuration is deployment-sensitive | Data loss or unsafe multi-replica writes | Verify Railway volume/path, backup and restore; define migration plan |
| P0 | Public signup intentionally disabled | Unsafe to bypass safety gate | Implement/test email verification, recovery and abuse controls before enabling |
| P0 | AI/court/Bhashini status not proven by key presence | Broken or misleading feature claims | Run controlled staging provider tests |
| P1 | Large main.py and static/index.html | Regression risk and slower changes | Route inventory/tests, then extract bounded modules incrementally |
| P1 | Legal corpus not yet indexed/versioned per roadmap | Unreliable citations and incomplete research | Build permitted source ingestion, provenance and citation evaluation |
| P1 | Physical purge and retention automation incomplete | Privacy/retention exposure | Define lifecycle, legal hold, purge and backup expiry |
| P1 | Multi-tenant target not yet demonstrated | Cross-organization data exposure | Design tenant model and test authorization isolation |
| P1 | Connect marketplace has professional-conduct implications | BCI advertising/solicitation and fee-model risk | Obtain written legal review before marketplace monetization |
| P2 | OCR/translation quality varies by scan/language | Poor document output | Build representative benchmark and correction flow |
| P2 | Dependency/container footprint may be heavy | Build time and operating cost | Profile before optimizing; pin and scan dependencies |

## 6. First implementation sprint

### Sprint 0 — Audit and operational baseline
1. Inventory routes, routers, environment variables, database tables and data flows.
2. Locate the actual test suite and run all tests.
3. Run scripts/smoke_test.py against production; record status and response markers.
4. Verify deployed Railway commit SHA against GitHub main.
5. Inspect Railway volume mount, DB path, storage-health endpoint and backup/restore evidence.
6. Check health and provider status endpoints without exposing secret values.
7. Create staging environment and release/rollback runbook.

**Exit gate:** reproducible source baseline, test results, production route results, known release SHA and verified persistence/backup status.

### Sprint 1 — Core reliability
1. Add CI to run tests and build checks on every pull request.
2. Add structured logging, request IDs and consistent error handling.
3. Add provider abstraction tests, bounded timeouts/retries and usage/cost telemetry.
4. Add route contract tests for existing public APIs.
5. Add UI regression checks for key web workflows.
6. Keep public registration disabled until verification/recovery controls pass.

**Exit gate:** green automated checks, no unresolved critical defects and tested provider failure handling.

### Sprint 2 — Data foundation
1. Inventory SQLite schema, indexes, triggers, migrations and row counts.
2. Design organization, membership, matter and document ownership model.
3. Add schema versioning and migration tooling.
4. Prototype PostgreSQL migration on sanitized data.
5. Add object-storage adapter and document lifecycle design.
6. Verify tenant isolation and restore from backup before live cutover.

**Exit gate:** repeatable migration rehearsal, reconciled data and security tests.

### Sprint 3 — Core paid workflow
1. Harden legal research structure and source attribution.
2. Add extraction quality tests for PDF/DOCX/scanned files.
3. Add source/citation verification and applicable-date handling.
4. Add usage quotas and subscription entitlements.
5. Add payment gateway in test mode, invoice and reconciliation flow.
6. Pilot with advocates and collect time-to-value/error feedback.

**Exit gate:** end-to-end paid-pilot workflow, quality benchmark, billing test and user acceptance.

## 7. First code implementation after architecture approval

Keep the first code PR small and testable:
1. Route inventory and baseline tests.
2. CI workflow.
3. Configuration module extraction with no behaviour change.
4. Health/readiness separation.
5. One router extraction at a time.

Do not rewrite app/main.py or static/index.html in one broad commit.

## 8. Verification checklist

- [ ] Complete repository tree inventory
- [ ] Full test suite executed
- [ ] Production smoke test executed
- [ ] Production release SHA reconciled
- [ ] Railway persistent volume and DB path verified
- [ ] Backup and restore drill evidenced
- [ ] AI provider call verified in staging
- [ ] Bhashini translation verified in staging
- [ ] Court-data partner health and correctness checked
- [ ] Authentication, consent and tenant-isolation tests completed
- [ ] Dependency and container scan completed
- [ ] Independent legal/privacy/security reviews scheduled

## 9. Audit limitations

This is a first-pass source audit of selected files. It is not a full repository-tree inventory, code execution, static-analysis report, penetration test, legal opinion, production incident review or certification. README/GTM statements are project-documented claims and require independent verification before launch.


## 10. Railway production inventory (read-only, 15 December 2026)

The connected Railway workspace was inspected without changing configuration or reading secret values.

- Project: BharatLegal AI.
- Environment: production.
- Service: bharatlegal-ai-web.
- Source: Rushi7371/Bharatlegal-AI-, branch main.
- Railway reports the service **Online**, one of one replicas running, zero recent failures and zero active warning/critical notifications in the returned status.
- Latest deployment: SUCCESS, created 7 December 2026.
- Deployed commit: 59863f190aadd4f780664d4f12cf9306403bef01.
- One live 500 MB volume named bharatlegal-user-data is mounted to the service at /app/data.
- One Railway service domain is configured on port 8080.
- No staged Railway changes were present.
- The deployment commit matches the main branch base SHA observed when the architecture pull request was opened.

### Service variable names observed (values intentionally not accessed)

Present on the service:
- BHARATLEGAL_DB_PATH
- BHARATLEGAL_SESSION_SECRET
- BHASHINI_API_KEY
- BHASHINI_INFERENCE_KEY
- ECOURTSINDIA_PARTNER_API_KEY
- GEMINI_API_KEY
- GEMINI_MODEL
- OPENAI_API_KEY

Not present in the service variable-name inventory:
- BHASHINI_USER_ID
- BHASHINI_PIPELINE_ID
- BHASHINI_ENABLED
- BHARATLEGAL_DOCUMENT_ENCRYPTION_KEY

Implications:
- The README's required persistent mount path exists at the Railway service level. The actual BHARATLEGAL_DB_PATH value and storage-health response still need to be checked without disclosing secrets.
- Based on the inspected Bhashini code, the missing user ID and pipeline ID prevent credential configuration; the missing enable flag also leaves the integration disabled by default. Bhashini translation should be treated as not production-ready until configured and tested.
- Based on the README's vault behaviour, the missing document encryption key means the encrypted matter vault should fail closed until a valid key is securely configured. Do not create or rotate this key casually; existing encrypted content may depend on it.
- OpenAI/Gemini and court-partner key names are present, but this does not establish that credentials, quotas, provider permissions or requests work.
- No secret values were read, copied, printed or changed.

### Runtime verification still outstanding

Railway reports deployment and replica health, not full application correctness. The following remain to be run:
1. Execute the repository's six-route read-only smoke test against the production URL.
2. Check /api/system/storage-health and inspect safe fields only.
3. Check /api/bhashini/status and /api/courts/data-status.
4. Run a controlled provider request only in staging, with explicit cost and data controls.
5. Verify current deployed source SHA against the repository and confirm a rollback plan.


### Additional deployment configuration discrepancy

- The repository's railway.json specifies the Dockerfile builder, Uvicorn start command and /api/health health check.
- The live Railway service description currently reports builder RAILPACK and does not expose those same start/health fields in the returned service config.
- This may reflect dashboard-level configuration overriding repository configuration. It must be reconciled before changing the builder: inspect Railway build/deploy settings, confirm the actual deployed image/build logs, and verify that the runtime includes the Dockerfile's Tesseract language packs and other system dependencies.
- Do not switch the live builder or redeploy until the discrepancy is understood and a rollback is available.


## 11. Full repository-tree and CI baseline (15 December 2026)

A recursive Git tree inventory of main completed without truncation:
- 231 total entries across the repository.
- 85 files under tests/.
- Three existing GitHub Actions workflows: court-data-checks.yml, police-directory-tests.yml and stage5-qa.yml.
- The project already uses unittest discovery; it does not rely on pytest as the primary test runner.
- The existing Stage 5 QA workflow runs `python -m unittest discover -s tests -v`, which executes the full test discovery suite.
- app/main.py is 3,647 lines in the inspected main revision and approximately 213 KB. It contains numerous route declarations, including account, privacy, matter, document, court, FIR, scan, drafting and exam endpoints, plus registered Bhashini/newsroom/matter-sharing routers.

### CI evidence

On the architecture branch commit `3070f793b18e3dacb2cf1b699c090f920212efa0`:
- GitHub Actions Stage 5 QA run #578 completed successfully. Its regression-tests job passed, including the full unittest discovery command.
- GitHub Actions Court data foundation checks run #411 completed successfully, including module compilation, court-data unittest discovery, police source catalogue tests and source registry validation.

On commit `cd064d20be3a0bfef1530a84e9646e185ad56033`:
- A new read-only production smoke job completed successfully in Stage 5 QA run #579. It invokes scripts/smoke_test.py, which checks six public routes (/, /classic, /scanner, /news, /exams and /api/health) for HTTP 200 and expected response markers.
- The same run's full regression-tests job was still in progress at the time of this audit update; do not report that particular run as completed.
- Court data foundation checks run #412 was also in progress at the time of this update. Run #411 above is the completed evidence.

The six-route smoke test passing confirms those public page/health markers were available to the GitHub-hosted runner at test time. It does not verify authenticated workflows, provider calls, database health, legal research correctness or confidential document operations.

### Existing route and operational endpoint evidence

- `GET /api/system/storage-health` exists and returns safe booleans for whether the configured account database is on the persistent mount, whether the database file exists and whether its parent directory is writable. The implementation does not reveal the database path.
- `GET /api/health` returns application status and whether an AI key variable is present; this is not an authenticated provider health test.
- `GET /api/courts/data-status` and `GET /api/courts/provider-health` exist.
- Bhashini status is registered by the Bhashini router at `GET /api/bhashini/status`.
- The Bhashini adapter's status reports configured/enabled state based on BHASHINI_USER_ID, BHASHINI_API_KEY, BHASHINI_PIPELINE_ID and BHASHINI_ENABLED. The live Railway variable-name inventory from the earlier section lacks the user ID, pipeline ID and enable flag.
- The storage-health endpoint should be called before any data migration or encryption-key change. It was not directly queried in this audit because the web access route to the Railway host was not available from the inspection channel. The production smoke test covers only the six documented public checks.

## 12. Updated implementation decisions

1. Keep the current unittest suite and build on its conventions; do not introduce pytest solely for preference.
2. Preserve the three existing workflows. Consolidate overlapping checks only after their triggers and coverage are mapped.
3. Keep the six-route read-only production smoke check in Stage 5 QA.
4. Add a dedicated non-secret storage/provider diagnostics job only after defining which endpoints are safe to expose to CI and how their response is asserted.
5. Prioritize route inventory, configuration/health tests and module boundaries before restructuring app/main.py.


## 13. Expanded production smoke verification (15 December 2026)

The smoke test was expanded from six route checks to nine checks by adding safe, read-only diagnostics:
- `GET /api/system/storage-health`: requires the app's safe `ok` field to be true and reports only persistent-mount/database-existence/writability booleans.
- `GET /api/bhashini/status`: checks the expected provider/configuration response schema and reports configured/enabled booleans without exposing credentials.
- `GET /api/courts/data-status`: checks the provider/configuration response schema and reports only whether the partner key is configured.

GitHub Actions Stage 5 QA run #581 on commit `8a84d957f55e8fd295fbe85c5add244672029e1d` completed successfully:
- Full unittest regression job: success.
- Read-only production route smoke job: success (all nine checks passed, because the script exits nonzero if any check fails).
- Court data foundation checks run #414 on the same commit: success.

The storage-health pass confirms that the running application's configured database directory is on the persistent mount and writable. The endpoint separately reports whether the database file exists; this is not a backup/restore verification. Bhashini/court status checks confirm route/schema availability and configuration booleans only; they do not prove authenticated provider connectivity or legal-data correctness.

## 14. Revised Sprint 0 status

**Completed with evidence**
- [x] Full recursive Git tree inventory (231 entries; no truncation).
- [x] Test/workflow inventory (85 test files; three workflows).
- [x] Full unittest discovery regression suite passed in Stage 5 QA.
- [x] Six original public production route checks passed.
- [x] Expanded nine-check production smoke test passed, including storage-health and safe provider configuration endpoints.
- [x] Court-data compilation, tests, police source-catalogue checks and source-registry validation passed.
- [x] Railway production deployment and volume inventory inspected read-only.

**Still outstanding**
- [ ] Confirm database backup exists and complete a restore drill.
- [ ] Confirm database file existence and review storage-health JSON evidence from CI logs.
- [ ] Validate Bhashini credentials/pipeline and actual translation in a controlled staging environment.
- [ ] Validate court-partner authenticated health and data correctness in staging.
- [ ] Resolve Railway RAILPACK vs repository Dockerfile configuration discrepancy without changing production until tested.
- [ ] Determine whether document encryption key is intentionally absent or must be provisioned; preserve existing ciphertext and never rotate without a migration plan.
- [ ] Complete authentication/authorization, tenant isolation, dependency and security review.

No production configuration, user data, volume contents, credentials or live deployment were modified during this sprint.


## 15. Sprint 1 foundation: shared runtime configuration

A first, deliberately narrow refactor was committed on `architecture/master-v1`:
- Added `app/runtime_config.py` to centralise the repository root, SQLite database path default, persistent-data directory and process-local translation cache primitives.
- Updated `app/main.py` to import those existing names from the new module; their names and runtime defaults are preserved.
- Added `tests/test_runtime_config.py` with standard-library `unittest` checks for the shared path and cache primitives.
- No secrets were moved into this module. Provider credentials continue to be read at their point of use.
- No database migration, data write, production variable change, deployment-builder change or Railway deployment was performed.

Verification status: source files were read back from the branch and the import replacement was confirmed. GitHub Actions did not return a workflow run for the latest commit at the time of this audit update; the new test is therefore committed but not yet reported as CI-passing. Run the repository's standard `python -m unittest discover -s tests -v` suite before treating this refactor as verified.


## 16. API diagnostics and route-contract regression coverage

Added `tests/test_api_diagnostics_contracts.py` to exercise existing diagnostic handlers without network calls or production data access. Coverage includes:
- Registration of the health, storage, Bhashini and court-provider diagnostic routes.
- Storage-health reporting for a writable persistent directory and for a database path outside the configured persistent mount.
- Bhashini configuration semantics: all three credentials are required, and the explicit enabled flag is independently required.
- Court-provider status disclosure: eCourtsIndia is identified as an independent third-party provider, not a Government of India API; partner tokens are not returned in status payloads.
- AI health output is tested as configuration-presence metadata, not proof of live provider connectivity.

The tests call handlers directly and do not contact Bhashini, eCourtsIndia, Gemini or OpenAI. They do not upload documents or modify production state. Verification remains pending until the full GitHub Actions regression workflow reports success for this commit.
