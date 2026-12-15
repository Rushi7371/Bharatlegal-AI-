# BharatLegal Connect — advocate onboarding release gates

## Current implementation

The development branch includes an authenticated advocate application API and a private reviewer workflow. Applicant identity, enrolment, practice-location, practice-area, evidence-reference and reviewer-note fields are stored together as a Fernet-encrypted payload. The database stores only the account owner, application state, encrypted payload and timestamps in the new secure tables.

Endpoints:

- `POST /api/advocates/applications` — submit one application per signed-in account.
- `GET /api/advocates/applications/me` — read only the signed-in applicant's application.
- `PUT /api/advocates/applications/me` — correct and resubmit a non-final application.
- `DELETE /api/advocates/applications/me` — withdraw a non-final application and replace the encrypted personal payload with a minimal encrypted tombstone; retain only the minimum audit metadata.
- `GET /api/advocates/staff/applications` — staff queue; disabled by default.
- `POST /api/advocates/staff/applications/{id}/decision` — staff decision; disabled by default.
- `GET /api/advocates/staff/applications/{id}/audit` — staff audit history; disabled by default.

Approval records an internal workflow decision only. It does not verify the advocate automatically, publish a profile, or enable directory search, referrals, booking, messaging or payment.

## Required hosting configuration

1. Configure `BHARATLEGAL_DOCUMENT_ENCRYPTION_KEY` in the hosting secret store using a newly generated Fernet key. Generate once in a trusted operator environment with:
   `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`
2. Store an independently protected recovery copy. Never commit the key, paste it into browser code, rotate it after encrypted records exist, or generate a replacement to recover old records. Loss of the key makes encrypted applications unreadable.
3. Keep `BHARATLEGAL_ADVOCATE_REVIEWER_WORKFLOW_ENABLED=false` until reviewer identity controls, staff MFA/step-up enforcement, Bar Council verification procedures, access logging, incident handling and privacy/legal review are signed off.
4. Only after those controls are actually implemented and tested should an authorised operator consider setting `BHARATLEGAL_ADVOCATE_REVIEWER_WORKFLOW_ENABLED=true`. This flag is an additional fail-closed release gate; it is not itself an MFA implementation.
5. Use a separate staging database and encryption key for staging. Do not test migrations or reviewer decisions against production records.

## Not yet release-ready

- Independent Bar Council verification procedure and evidence-handling SOP.
- Staff MFA/step-up enforcement for reviewer endpoints.
- Applicant correction and withdrawal are implemented; a documented retention schedule, account-level deletion handling and backup-expiry process still require operator/legal approval.
- Security review, abuse/rate limiting and operational monitoring for the new endpoints.
- Staging tests with persistent storage and backup/restore verification.
- Legal and privacy review of applicant notices and data lifecycle.
- Public advocate directory, ranking, matching, referrals, paid leads, consultations, messaging and payments remain disabled.

## Operational notice

Do not describe an application as a verified advocate profile. A reviewer must independently confirm enrolment with the issuing Bar Council through an authoritative channel. This software is not affiliated with or endorsed by the Bar Council of India, any State Bar Council, a court or a government authority.
