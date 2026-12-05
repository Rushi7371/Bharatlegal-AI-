# BharatLegal AI — Competitive Upgrade Plan (December 2026)

## Competitor identity
The exact domain "nyayasist.ai" could not be independently verified in this review. The publicly discoverable Indian legal-AI workspace matching the described product is NyayAssist at https://nyayassist.ai/. Confirm the intended domain before treating this comparison as definitive.

## Public NyayAssist offering reviewed
Its website advertises citation-backed Indian legal research, a 1.3 crore+ legal-record library (vendor claim, not independently audited), drafting, case tracking, matter/project workspaces, document storage, translation, fact graphs/timelines, meeting transcription, calendar and WhatsApp workflows. Its public MCP documentation describes 44 account-scoped tools.
Sources: https://nyayassist.ai/ ; https://nyayassist.ai/research ; https://hostedmcp.org/servers/nyayassist/nyayassist-mcp

## BharatLegal AI repository baseline
Repository reviewed: Rushi7371/Bharatlegal-AI- (main branch).
README and source show a FastAPI application with mobile/PWA experience, legal drafting, matter records and sessions, court-data integration via an independent eCourtsIndia partner, state/district/court selectors, OCR/translation and DOCX/PDF exports, English/Hindi/Marathi workflows with optional Bhashini, legal news, exam learning, Maharashtra police/FIR directory modules, privacy purpose controls, account export/request workflows, encrypted matter-document storage and legal-hold controls.
Repository presence does not prove every integration works in production. Provider-backed features depend on credentials, quotas, network and provider availability. Public registration is intentionally disabled pending email verification and account recovery.

## Competitive gap assessment

| Area | Evidence in BharatLegal AI repo | Gap / next validation |
|---|---|---|
| Research with pinpoint citations | Source-first principles and research direction documented | Verify retrieval, source provenance, paragraph/page pinpoints, citation validation and amendment dates end-to-end |
| Legal corpus | Court partner integration and official-source catalogue | Build a versioned, permitted corpus for central law + Maharashtra first; expose coverage and freshness |
| Connected matter workspace | Matter records and encrypted document vault | Connect research, source excerpts, documents, tasks, events and drafts under one matter |
| Case tracking | Court-data routes and selectors documented | Test CNR, cause lists, orders, hearing alerts, failure states and source timestamps with live provider |
| Drafting | Structured legal drafting documented | Add court-aware templates, fact provenance, missing-fact placeholders, version history and advocate approval |
| Document intelligence | OCR/translation and exports documented | Multi-document extraction, chronology, entities, contradictions and issue matrix with page evidence |
| Translation | English/Hindi/Marathi and optional Bhashini | Benchmark legal terminology; preserve original beside translation |
| Calendar/reminders | Not established as complete in reviewed baseline | Matter-linked calendar with date provenance and user confirmation |
| Meeting assistant | Not established as complete | Defer until core research/matter workflows are reliable |
| WhatsApp | Not established as complete | Defer until consent, authentication, tenant isolation and audit trail |
| API/MCP | Not established as complete | Read-first API/MCP only after scoped permissions, audit and rate limits |
| Trust/privacy | Significant privacy controls documented | Independent security review, backup/restore drills, tenant-isolation tests, retention/deletion verification |

## Build order

### P0 — Research trust and reliability
1. Map every research endpoint and provider call.
2. Each result must expose source title, issuing court/body, date, URL, pinpoint location where available, retrieval timestamp and jurisdiction.
3. Separate retrieved source text from model-generated explanation.
4. Validate citations against retrieved records; reject unsupported citations.
5. Add explicit not-found, provider-unavailable and incomplete-source states.
6. Create a curated Indian-law benchmark with expected primary sources, reviewed by practising advocates.
7. Test IPC/BNS transition dates, amendments, jurisdiction and stale law.

Release gate: benchmark legal propositions trace to sources and citation correctness is measured. No "zero hallucination" claims.

### P1 — Connected advocate workflow
1. Matter home: parties, court/CNR, next dates, tasks, documents, research and drafts.
2. Multi-file upload with evidence-linked chronology, issue list and missing-document checklist.
3. Draft from matter facts and selected authorities; unknown facts remain visible placeholders.
4. Version history and advocate approval before final export.
5. Calendar reminders only after date provenance and user confirmation.

Release gate: an advocate completes a representative matter workflow without copying context between disconnected modules.

### P2 — Maharashtra-first regional advantage
1. Validate district/court and police directory sources.
2. Display source, last-checked date, completeness and known limitations.
3. Marathi legal terminology QA and side-by-side original/translated documents.
4. Expand state-by-state only with documented sources and repeatable verification.

Release gate: directory data must not be represented as live FIR access or a complete official database unless the integration supports that claim.

### P3 — Platform extensions
Calendar/notifications; WhatsApp; read-first API/MCP with scoped tokens, tenant isolation, rate limits and audit logs; meeting assistant and advanced fact graphs after core workflows are validated.

## Immediate engineering sequence
1. Run automated tests and the read-only production smoke test.
2. Inspect actual research/court/document routes and provider health; record working, failing and unconfigured paths.
3. Add tests around high-risk existing flows before changing them.
4. Implement P0 in a feature branch, run tests and smoke checks, then open a pull request.
5. Deploy only after reviewed diff, passing checks and rollback point. Do not change production secrets or enable public registration as part of this work.

## Product rules
- Do not copy competitor code, text, branding or proprietary datasets.
- Do not imply government affiliation.
- Never invent citations, case status, police/FIR access, hearing dates or legal deadlines.
- Show source attribution; link externally only when verification or an unavailable authorised in-app service requires it.
- A feature is not complete until it passes a defined acceptance test.
