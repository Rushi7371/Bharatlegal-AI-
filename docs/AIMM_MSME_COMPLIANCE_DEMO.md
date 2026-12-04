# AIMM 2026 — MSME Legal Compliance Demo

## Purpose
A focused BharatLegal AI workflow for a Maharashtra MSME to receive a preliminary legal/compliance issue map. This is a product demonstration for the AIMM 2026 Industry & Society positioning.

## User flow
1. Open `/msme-compliance` from the separate workspace navigation entry.
2. Select one of the 36 Maharashtra districts, business type, approximate workforce and output language.
3. Describe business activity and optional compliance concerns.
4. The backend requires a signed-in account and a current affirmative `ai_processing` privacy preference before calling the configured AI provider.
5. The user receives a preliminary assessment with applicability questions, indicative records, a verification plan and professional-review checklist. The page supports copy and print.

## Backend
- `POST /api/msme-compliance/assessment`
- Validates district and language.
- Uses the existing `_require_privacy_consent` gate and `ask_model` provider abstraction.
- Does not save the business profile or assessment as a matter.
- Does not claim live government portal access or source retrieval.

## Safety and accuracy boundaries
- This is an AI-generated preliminary issue map, not legal advice, a compliance certificate or a complete compliance register.
- The prompt forbids invented statute citations, section numbers, circulars, URLs, forms, fees and deadlines.
- The assessment identifies potential issue areas and official authorities for verification; the current implementation does not perform a live lookup of those authorities.
- Users must verify current applicability and requirements with official authorities and qualified professionals.
- Users are warned not to enter personal identifiers, confidential client information or trade secrets.
- No claim of DPDP certification or production legal accuracy is made.

## Verification
Run:
```bash
python -m unittest tests.test_msme_compliance tests.test_msme_compliance_page -v
```

The demo should be evaluated with representative MSME scenarios and professional review before being described as validated or production-ready.


## Evidence-linked issue engine — next milestone

The source-backed extension adds:
- `app/msme_compliance.py`: a deterministic first-pass issue map and a curated official-source register.
- `POST /api/msme-compliance/issue-map`: local rule-based flags; no AI provider call and no profile persistence.
- `GET /api/msme-compliance/sources`: source register with a review date and scope notes.
- The AI assessment receives the same issue map and source notes as context. It is instructed not to claim live source retrieval or invent legal details.
- The UI displays each flag, why it was raised, missing facts to confirm, and links to official sources.

### Current source coverage
- Ministry of Labour & Employment: Labour Codes and Central Rules index.
- Maharashtra DISH: industrial safety and factory oversight.
- MPCB: Consent to Establish / Consent to Operate and application-document guidance.
- Udyam portal: MSME classification.
- CBIC: GST law and registration guidance.

### Legal-status safeguards
- The source register is dated 2026-12-04; that is a review date, not a commencement date for any law.
- Labour-code applicability and Maharashtra-specific rules/notifications must be reconciled before the system states a definite obligation. The official Maharashtra DISH page still describes legacy Factories Act / Maharashtra Factories Rules functions; the engine flags this as a source-reconciliation task rather than silently choosing one regime.
- GST is not reduced to a turnover-only test; the issue map asks for supply type, aggregate turnover, inter-State/e-commerce activity, exemptions and compulsory-registration factors.
- MPCB flags are only review triggers; actual category and consent applicability are to be confirmed with MPCB.
- Udyam classification requires both investment and turnover measures; the engine does not certify a category.
- A missing flag does not mean exempt or compliant. No live portal, account, licence register or filing status is checked.

### Verification
Run:
```bash
python -m unittest tests.test_msme_compliance tests.test_msme_compliance_page tests.test_msme_compliance_engine -v
```


## Guest mode (no sign-in)

The MSME page now uses the public `POST /api/msme-compliance/issue-map` endpoint to provide an on-screen, deterministic preliminary issue map without account authentication, AI-provider calls or profile persistence. The guest output includes the supplied business profile, rule-based review flags, facts to confirm, official source links and limitations. It must not be described as an AI-generated legal opinion or a verified compliance result.

The separate `POST /api/msme-compliance/assessment` endpoint remains account-authenticated and consent-gated for any future AI-generated explanation. Guest mode does not bypass that privacy boundary.


# Compliance Calendar — Guest Mode

## Purpose
A separate, optional BharatLegal AI module for users to track dates that they have independently confirmed with a qualified professional or official authority.

## Guest-mode behaviour
- No sign-in required.
- Records are stored in browser localStorage on the current device only.
- No business profile or reminder data is sent to BharatLegal AI servers.
- Users can add, edit, complete, reopen, delete, filter and export a JSON backup of reminders.
- Optional monthly/yearly recurrence creates the next reminder only after the user marks the current one complete.
- The page shows overdue and due-soon alerts when opened.

## Date and legal safeguards
- Users enter the due date; the product does not calculate, infer or prescribe statutory filing dates.
- The optional authority and reference fields help the user record who confirmed the date and where it came from.
- Recurrence is a user-selected personal reminder pattern, not a statement of statutory frequency.
- No live government portal, filing status, licence register, email, push or background notification is checked or sent.
- Clearing browser storage may erase reminders. Users should export a backup if they need a copy.

## Route
- `/compliance-calendar`

## Verification
Run:
```bash
python -m unittest tests.test_compliance_calendar -v
```



## Evidence register (local-only)
- Each calendar reminder can hold up to five supporting files (PDF, PNG, JPG/JPEG, WEBP, DOC and DOCX), each limited to 8 MB.
- File bytes are stored in the browser's IndexedDB; reminder metadata is stored in localStorage. Nothing is uploaded to BharatLegal AI servers.
- Users can download or remove an attachment, and deleting a reminder removes its associated local evidence files.
- JSON backup exports reminder metadata but not the file bytes. Users should retain separate copies of original documents.
- Browser storage may be cleared by the user, browser settings or device cleanup. This is not a secure document vault or substitute for an encrypted case-management repository.
- Do not upload confidential client papers unless the device/browser is appropriately protected and the user is authorised to store them.

## Lawyer discovery concept — regulatory gate
- The proposed India lawyer marketplace must not launch as an advertising, solicitation, paid-ranking, lead-selling or commission-based marketplace without a written opinion from qualified Indian legal counsel and confirmation of any applicable Bar Council of India / State Bar Council requirements.
- BCI Rule 36 prohibits advocates from soliciting work or advertising directly or indirectly. The Ministry of Law and Justice's Lok Sabha answer dated 9 August 2024 states that the prohibition remained in force and notes BCI directions for cease-and-desist notices to online platforms.
- A conservative discovery pilot, only after legal review, may be limited to factual advocate information and verification. Do not add star ratings, testimonials, "best lawyer" claims, sponsored placement, bid/lead auctions, referral commissions or promotional profile copy.
- The 2008 Rule 36 website-information exception and its precise scope must be confirmed against the current authoritative rules and applicable BCI/State Bar Council directions before publishing advocate profiles. Do not assume a general marketplace is covered by that exception.
- Client-initiated booking, engagement, payment, escrow and fee negotiation remain disabled until the legal model is reviewed and approved.
- Official reference: Ministry of Law and Justice / PIB, "Regulation for Online Legal Services", 9 August 2024: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2043470&lang=2&reg=3
- Official reference: Bar Council of India Rules: https://www.barcouncilofindia.org/info/bci-rules


## Advocate Network — pre-launch design
- A separate `/advocate-network` page explains the proposed professional network and its regulatory gate.
- The page is informational only. It does not collect advocate applications, publish profiles, match clients, sell leads, accept bookings or process payments.
- A future verification workflow must distinguish user-submitted evidence from independent confirmation by the issuing State Bar Council. A self-declaration or uploaded Sanad image alone is not independent verification.
- Proposed verification evidence may include enrolment details and Certificate of Practice / verification status where applicable; the exact checks and profile fields require counsel and Bar Council review.
- Rule 36 restricts direct or indirect solicitation and advertising. The Ministry of Law and Justice's Lok Sabha answer of 9 August 2024 says the prohibition remained in force and notes BCI directions for cease-and-desist notices to online platforms.
- Primary references: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2043470&lang=2&reg=3 ; https://www.barcouncilofindia.org/info/bci-rules ; Maharashtra & Goa advocate portal: https://app.barcouncilmahgoa.org/
- No assumption is made that a generic lawyer marketplace, paid placement, referral commission, lead sale or booking flow is permitted.


## Advocate Verification Desk prototype
- Separate route: `/advocate-verification-desk`, linked from the primary workspace.
- Provides a six-stage proposed review sequence and an eight-item demo checklist.
- Checklist state exists only in page memory for the current browser tab; it is not saved or transmitted.
- No real advocate applications, identity data, enrolment numbers, certificates, contact details or client information are accepted or stored.
- No independent verification is performed and no verification decision or public profile is issued by this prototype.
- Before any operational rollout, implement authenticated role-based staff access, secure data storage, consent and retention controls, audit logging, source-specific verification procedures, and counsel-approved profile/display rules. The current account system does not expose an established staff-role/administrator authorization model, so this prototype deliberately does not pretend to be an access-controlled back office.


## Advocate operations staff access foundation
- Account role is derived server-side from deployment allowlists: `BHARATLEGAL_ADMIN_EMAILS` and `BHARATLEGAL_ADVOCATE_REVIEWER_EMAILS` (comma-separated exact email addresses).
- Client-supplied role values are not accepted. Existing accounts default to `user`; no public self-service role assignment or registration path is introduced.
- `GET /api/account/me` returns the resolved role. `GET /api/advocate/verification/access` reports whether the signed-in user is allowlisted. `GET /api/advocate/verification/staff` is gated by the server-side reviewer/admin allowlist.
- The staff endpoint deliberately returns no applicant records and reports `records_enabled: false`. No real advocate data should be collected until secure records storage, audit trails, retention/deletion controls, consent, and approved verification procedures are implemented.
- Railway environment allowlists are not configured by this code change. An authorised deployment operator must add exact staff emails in Railway Variables before any staff account can pass the gate.
