# BharatLegal Connect — implementation baseline v1

**Branch:** architecture/master-v1  
**Status:** private browser-only preview implemented; no public marketplace or advocate onboarding backend  
**Purpose:** build a professional collaboration layer without activating potentially impermissible advertising, solicitation, paid lead generation or referral economics.

## Delivered in this increment
- Private legal issue preparation page at /connect/prepare with category, jurisdiction, factual summary, desired outcome, deadline, chronology, document-type checklist and questions for counsel.
- Browser-only summary generation and local text export; no API submission, server persistence, lead routing or advocate matching.
- Privacy warnings advise users to omit sensitive identifiers and client-confidential details.
- Dedicated mobile-first Connect page at /connect.
- Clear separation between citizen preparation, advocate profile preparation and AI-assisted legal workflows.
- Private advocate profile draft builder. All field processing is client-side in the current browser tab.
- Draft preview and local plain-text export; no API submission, database persistence, analytics event or public publication.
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

## Required gates before backend onboarding
1. Written Indian professional-conduct opinion addressing Rule 36, permitted profile fields, directory/search design, contact flow, referrals, fees, payments, ratings and platform promotion.
2. Data-protection review: purpose limitation, notice/consent, data minimisation, retention/deletion, access control, breach handling and processor contracts.
3. Authoritative verification process with source permission, evidence provenance, reviewer identity, decision states, correction/appeal and periodic re-check.
4. Authentication and MFA for operations users; role separation and append-only audit.
5. Threat model, secure document upload/storage, malware scanning, encryption/key management and access logs before accepting certificates.
6. Written launch approval and staging test evidence.

## Next engineering increments
- Build non-public issue/timeline preparation for citizens without routing leads to advocates.
- Define Connect domain/API contracts behind a disabled feature flag.
- Implement authenticated advocate onboarding only after privacy notice, consent, security and retention design are approved.
- Add operational verification queue and evidence provenance only after authoritative source access is confirmed.
- Revisit public profile/contact features after written legal clearance.

## Truthful status
This increment is a working browser-only prototype, not a production marketplace. It does not accept applications, verify advocates, create bookings, process payments or connect clients with advocates. No production deployment or merge is performed by this work.
