# BharatLegal Connect — implementation baseline v1

**Branch:** architecture/master-v1  
**Status:** private Connect preview plus development-only encrypted advocate application workflow; no public marketplace  
**Purpose:** build a professional collaboration layer without activating potentially impermissible advertising, solicitation, paid lead generation or referral economics.

## Delivered in this increment
- Private legal issue preparation page at /connect/prepare with category, jurisdiction, factual summary, desired outcome, deadline, chronology, document-type checklist and questions for counsel.
- Browser-only summary generation and local text export; no API submission, server persistence, lead routing or advocate matching.
- Privacy warnings advise users to omit sensitive identifiers and client-confidential details.
- Dedicated mobile-first Connect page at /connect.
- Clear separation between citizen preparation, advocate profile preparation and AI-assisted legal workflows.
- Private advocate profile draft builder. All field processing is client-side in the current browser tab.
- Draft preview and local plain-text export; no API submission or public publication from the draft builder.
- Separate signed-in advocate application page with versioned consent, dedicated Fernet encryption before storage, applicant-only status and withdrawal.
- MFA-gated staff review queue, source/method/reference recording and append-only audit metadata.
- Dedicated application-key custody runbook; intake fails closed until the key is provisioned. No production key or deployment change has been made.
- Explicit non-enabled capability list: public directory, ranking, matching, paid leads, commissions, booking, chat/video and payments.
- Professional-conduct and privacy warnings embedded in the experience.

## Product scope
### Safe preview capabilities
1. Private profile draft preparation for an advocate's own records.
2. Citizen-side legal issue and chronology preparation, with local export only.
2. Citizen-side issue/timeline preparation can be added as a separate non-referral tool.
3. AI document and research tools remain in the existing BharatLegal AI workspace; professional review is explicit.

### Disabled pending legal and operational approval
- Public profiles and searchable advocate directory.
- Client-to-advocate matching, introductions or lead transfer.
- Sponsored placement, paid ranking, referral fees, per-minute commissions or lead sales.
- Booking, consultation payments, escrow, ratings/reviews or promotional claims.
- Any representation that BharatLegal verifies enrolment or Certificate of Practice without an authorised source and documented human review.

## Required gates before production activation and public features
1. Written Indian professional-conduct opinion addressing Rule 36, permitted profile fields, directory/search design, contact flow, referrals, fees, payments, ratings and platform promotion.
2. Data-protection review: purpose limitation, notice/consent, data minimisation, retention/deletion, access control, breach handling and processor contracts.
3. Authoritative verification process with source permission, evidence provenance, reviewer identity, decision states, correction/appeal and periodic re-check.
4. Authentication and MFA for operations users; role separation and append-only audit.
5. Threat model, secure document upload/storage, malware scanning, encryption/key management and access logs before accepting certificates.
6. Written launch approval and staging test evidence.

## Next engineering increments
- Complete full regression validation for the encrypted intake branch and test the deployment package in an isolated staging environment.
- Provision and escrow the dedicated application encryption key only through an approved hosting change; complete a database-plus-key restore drill.
- Provision the separate staff MFA key through an approved change, enroll named reviewers, and test access, recovery and audit end to end.
- Add retention scheduling, correction/appeal workflow and second-reviewer controls before production application intake.
- Add private evidence storage only after malware scanning, MIME/size validation, access logging, retention/deletion and incident response are ready.
- Revisit public profile/contact features only after a separate professional-conduct and privacy assessment.

## Truthful status
This development increment includes a private browser-only preparation preview and an encrypted, authenticated advocate application workflow. The application workflow is not deployed to production and remains unavailable until its dedicated encryption key and staff operations are configured. It does not publish profiles, certify advocates, create bookings, process payments or connect clients with advocates. No production deployment, secret change or database migration is performed by this work.
