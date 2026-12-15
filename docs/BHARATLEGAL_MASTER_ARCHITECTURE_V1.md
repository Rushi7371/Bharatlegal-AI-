# BharatLegal AI — Master Product & Technical Architecture v1.0

**Status:** Proposed implementation baseline  
**Date:** 15 December 2026  
**Strategy:** Upgrade existing codebase; mobile-first web launch; ecosystem expansion

## 1. Mission and positioning

Build an India-first legal technology ecosystem for advocates, law firms, legal teams, students, researchers and citizens. The initial commercial wedge is the advocate workflow: understand matter documents, research applicable law from traceable sources, prepare reviewable drafts and manage matter work.

BharatLegal AI is independent software. It is not a government portal, does not represent a court and does not replace professional legal judgment.

## 2. Product portfolio and release order

| Product | Users | Initial scope | Commercial role |
|---|---|---|---|
| BharatLegal AI | Advocates, researchers | Grounded research, drafting, document analysis | First paid product |
| BharatLegal Documents | Professionals, businesses, citizens | OCR, extraction, templates, review and exports | Early transactional revenue |
| BharatLegal Court Services | Advocates, litigants | Court information and supported workflows through authorized sources | Workflow retention |
| BharatLegal Academy | Students, exam candidates | Original learning content and assessments | Subscription vertical |
| BharatLegal Enterprise | Law firms, corporate teams | Matters, teams, contracts, audit and reporting | B2B SaaS |
| BharatLegal Connect | Clients and legal professionals | Secure appointment and communication infrastructure | Later, compliance-gated |

Release sequence:
1. Stabilize and monetize AI/document workflows.
2. Improve source-grounded research and matter management.
3. Improve court workflows and document automation.
4. Pilot Academy and firm SaaS.
5. Build Connect only after written review of BCI rules and the proposed advertising, ranking, referral, fee and payment model.

Do not copy AstroTalk's per-minute commission or lead-generation mechanics without a specific Indian professional-conduct opinion.

## 3. Architecture principles

- Upgrade the current codebase; preserve working functionality.
- Start with a modular monolith and explicit module boundaries. Extract services only when justified.
- API-first contracts; web is the first launch client.
- Primary-source grounding, provenance and citation verification.
- Human review before generated legal work is treated as final.
- Consent, least privilege, tenant isolation, auditability and retention are core requirements.
- No secrets in source control, logs, prompts, test fixtures or client-side bundles.
- Separate implemented, verified and launch-ready status.
- Avoid premature microservices and unsupported integrations.

## 4. Target logical architecture

~~~text
Mobile-first Web UI / Professional Workspace / Admin
                         |
                  FastAPI API Layer
       Auth | RBAC | Consent | Rate Limits | Validation
                         |
                Modular Application Core
  -------------------------------------------------------
  Legal AI | Research | Documents | Matters | Court Data
  Academy  | Enterprise | Connect (gated) | Billing
  -------------------------------------------------------
                         |
                 Shared AI Orchestrator
 Intent -> Retrieval -> Provider -> Validation -> Output
                         |
                 Integration Adapters
 LLM providers | Bhashini | Court-data partner | Payments
                         |
                   Data Services
 PostgreSQL | Object Storage | Redis/Queue | Search/Vector
                         |
            Observability / Audit / Backups
~~~

## 5. Target code boundaries

Proposed destination structure, to be introduced incrementally. These folders are not claimed to exist today.

~~~text
app/
  main.py
  core/          # config, security, permissions, consent, observability
  api/           # dependencies, errors, health
  modules/
    identity/
    organizations/
    matters/
    documents/
    legal_ai/
    legal_research/
    court_services/
    academy/
    enterprise/
    connect/     # feature-flagged and compliance-gated
    billing/
    privacy/
  integrations/
    llm/
    bhashini/
    court_data/
    payments/
    email/
    storage/
  data/          # migrations, repositories, models
tests/
  unit/
  integration/
  security/
  evaluation/
docs/
  architecture/
  runbooks/
  decisions/
~~~

Move one bounded capability at a time. Preserve current routes with compatibility tests before extracting handlers from the existing entry point.

## 6. Shared domain model

Proposed core entities:
- User: identity, verified contact, status and authentication metadata.
- Organization: law firm or company tenant.
- Membership: user, organization, role and status.
- Matter: owner/organization, jurisdiction, status and metadata.
- MatterMembership: explicit matter access and role.
- Document: matter, storage key, type, digest, encryption metadata, version and lifecycle status.
- DocumentProcessingJob: OCR/extraction/translation state, provider and failure reason.
- ResearchSession: query, jurisdiction, applicable date and user.
- SourceRecord: publisher, canonical URL, issuing body, publication/effective dates, version and retrieval timestamp.
- Citation: source record, pinpoint reference, quoted span and verification state.
- AIInteraction: purpose, provider/model, consent version, usage and safe audit metadata.
- Subscription, Entitlement, UsageEvent and Invoice.
- PrivacyPreference, PrivacyRequest, AuditEvent and LegalHold.
- AcademyCourse, Lesson, Assessment, Attempt and Result.
- AppointmentRequest and ProfessionalProfile only after Connect legal review.

Every tenant-owned record must carry an organization or owner scope. Authorization is enforced server-side, not only in the UI.

## 7. Data and storage strategy

### Current source-documented state
The README describes SQLite for accounts and matters, configured by BHARATLEGAL_DB_PATH. Railway persistence depends on a volume mounted at /app/data and the database path pointing into that mount. The encrypted document vault currently stores encrypted file blobs in the database.

### Target state
- PostgreSQL for primary transactional data.
- pgvector only when a measured retrieval use case justifies it.
- Private object storage for document bytes; database stores metadata and object keys.
- Redis for rate limits, cache and job coordination where needed.
- Durable background jobs for OCR, indexing and large document processing.
- Tenant-scoped migrations, indexes and tested backup/restore.

### Migration sequence
1. Inspect SQLite schema, indexes, triggers, data volume and backup state.
2. Add migration tooling and explicit schema versions.
3. Define stable IDs and tenant ownership.
4. Build deterministic export/import with reconciliation counts.
5. Test against sanitized data; verify row counts, foreign keys and audit history.
6. Take a verified backup and schedule a controlled maintenance window.
7. Migrate, run read/write and authorization checks, retain rollback path.
8. Remove SQLite compatibility only after production verification and restore drills.

Do not run multiple independent SQLite writers across replicas. Do not migrate live data without explicit backup and rollback.

## 8. AI and legal research architecture

Request pipeline:
1. Authenticate and resolve tenant/matter permissions.
2. Enforce current purpose-specific consent.
3. Classify task, jurisdiction and applicable date.
4. Retrieve only authorized documents and permitted legal sources.
5. Preserve provenance and passage-level references.
6. Generate structured output with assumptions, uncertainty and missing facts.
7. Verify citations and quoted text against retrieved passages.
8. Return sources, effective dates and professional-review notice.
9. Record provider, model, latency and cost with safe audit metadata.

Each legal source should preserve publisher/issuing body, canonical URL, jurisdiction, publication/effective date, amendment/repeal status, version, retrieval timestamp, permissions and content hash. Support exact citation, phrase, topic, court, date and jurisdiction search.

Never invent case citations, statutory provisions, paragraph numbers or deadlines. Flag conflicting, stale, unavailable or uncertain sources. Account for legal transitions such as IPC/BNS and commencement/amendment dates.

Use a provider abstraction for OpenAI, Gemini and future providers. Add timeouts, bounded retries, circuit breakers, structured errors, cost controls and model-specific evaluations. Credentials remain in the hosting secret store.

## 9. Security, privacy and professional compliance

- Secure cookies, password hashing, CSRF protection where applicable, session revocation and abuse throttling.
- MFA for professional and administrator accounts.
- Organization and matter-level RBAC; deny by default.
- Encryption in transit and at rest; documented document-key lifecycle and recovery.
- Secret management and rotation.
- Append-only audit events for sensitive access and administrative actions.
- Data minimization, retention, export/correction/erasure workflows and backup expiry.
- Explicit consent for AI processing, cloud matter storage, third-party court data and optional language providers.
- Provider data-processing and retention assessment before sending confidential content.
- Security testing, dependency scanning, incident response and restore drills.
- DPDP Act/Rules obligations and commencement dates require qualified counsel review; do not claim compliance or certification merely because a privacy module exists.
- Advocate advertising, solicitation, referrals, rankings, reviews, commissions and fee handling require written review under applicable BCI rules before Connect launch.

## 10. API and frontend standards

- Introduce versioned API contracts under /api/v1 for new interfaces; preserve existing routes during migration.
- Use Pydantic schemas and consistent error envelopes.
- Add request IDs, pagination, idempotency for payment/mutation endpoints and rate limits.
- Keep provider credentials and privileged operations server-side.
- Mobile-first responsive web with accessible forms and clear loading/error states.
- Separate citizen, advocate, organization-admin and platform-admin experiences with explicit permission checks.
- Do not imply court filing or government affiliation unless the exact integration is authorized and verified.

## 11. Commercial model

Validate willingness to pay with design partners; proposed prices are hypotheses, not market facts.

Early monetization:
- Professional AI subscriptions with fair usage quotas.
- Document processing and defined document workflows.
- Academy subscriptions and paid assessments.
- Firm/team SaaS subscriptions.
- Enterprise contracts and APIs after security/support readiness.

Track gross margin per workflow, AI cost, activation, time-to-value, repeat usage, conversion, churn and support burden. Keep Connect monetization gated by legal review.

## 12. Environments and release management

- Separate local, staging and production environments.
- Use staging for schema, provider, privacy and integration tests.
- CI: unit/integration tests, lint/type checks where configured, security checks and build verification.
- Deploy immutable commits; record release SHA and migration version.
- Health/readiness checks distinguish app health from provider health.
- Smoke tests are read-only and do not call paid providers unless explicitly configured.
- Rehearse rollback and backup restore.
- Feature-flag incomplete modules; keep public signup disabled until verification, recovery and abuse controls are launch-ready.

## 13. Milestones and quality gates

| Milestone | Deliverable | Exit gate |
|---|---|---|
| M0 | Repository/deployment audit | Known routes, data flows, release SHA and defects |
| M1 | Production foundation | Reproducible tests, staging, backups, rollback |
| M2 | Core AI/document paid pilot | Verified workflows, quality benchmark, billing |
| M3 | Research corpus | Versioned sources and citation benchmark |
| M4 | Matter workspace | Tenant isolation, secure documents, audit |
| M5 | Academy and firm SaaS | Pilot usage and payment validation |
| M6 | Connect infrastructure | Written regulatory review and safeguards |
| M7 | Scale | Performance, DR, support and enterprise controls |

A feature is **implemented** when code/UI/API exist; **verified** when automated and realistic end-to-end tests pass; **launch-ready** when quality, security, privacy, performance, support, compliance and commercial gates pass. A green deployment alone is not completion.
