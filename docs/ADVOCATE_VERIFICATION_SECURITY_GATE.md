# Advocate verification: secure operations gate

## Current production boundary

The Advocate Verification Desk is a workflow prototype, not an operating verification service. The current staff-access foundation resolves roles from server-side Railway allowlists:

- `BHARATLEGAL_ADMIN_EMAILS`
- `BHARATLEGAL_ADVOCATE_REVIEWER_EMAILS`

No role is granted from browser input. The staff API remains gated. The current staff response deliberately reports `records_enabled: false`. Do not create applicant records, accept certificates, or publish advocate profiles until the gates below are completed.

## Required gates before accepting applicant information

### 1. Legal and purpose review
- Obtain written review by qualified Indian counsel of the proposed verification activity, the information displayed, the consent wording, and applicable Bar Council requirements.
- Define the platform's role (independent verification support, not a Bar Council or government authority).
- Obtain a documented purpose and lawful-basis assessment and a clear privacy notice before collection.
- Collect only fields necessary for the defined verification purpose. Do not collect client matter details, case files, Aadhaar copies, biometrics, or unrelated personal information as a default.

### 2. Applicant consent and transparency
- Provide a separate, affirmative consent step before submission.
- Explain each source check, any third-party disclosure, the intended display fields, retention, withdrawal route, correction/appeal route, and contact for grievances.
- Do not treat a general account sign-in or a staff checklist as applicant consent.
- Do not make a public profile or searchable listing the default outcome.

### 3. Storage and encryption
- Keep operational record creation disabled until a dedicated encryption key is configured in the hosting secret store and a tested key-rotation/recovery procedure exists.
- Encrypt sensitive applicant payloads before database writes; do not rely only on disk/volume encryption.
- Keep encryption keys outside the database and source repository. Restrict key access to named operators and document break-glass access.
- Use the persistent database volume, verify the active database path, and test encrypted backups and restore.
- Avoid storing raw identity documents where a source reference and verification outcome are sufficient. If documents are essential, enforce file type/size limits, malware scanning, encrypted storage, access logging, and deletion lifecycle.

### 4. Access control and reviewer separation
- Maintain separate admin and reviewer roles, least privilege, and server-side authorization on every read/write endpoint.
- Require strong authenticated staff accounts and a documented offboarding process.
- Scope each case to assigned reviewers; prevent bulk export by default.
- Record who viewed, created, changed, downloaded, exported, or deleted a record. Never log document contents, credentials, or full identity numbers.
- Require a second-person approval for adverse decisions, public display permission, and exceptional exports.

### 5. Audit, retention, and applicant rights
- Use append-only audit events for case state transitions and sensitive access.
- Define retention by data category and purpose; implement scheduled deletion and backup expiry before launch.
- Support applicant access, correction, withdrawal, grievance, and appeal workflows with human review.
- A legal hold must be explicit, scoped, time-bounded/reviewed, and auditable. It must not silently disable all deletion indefinitely.
- Test restoration, deletion propagation, incident response, and access revocation.

### 6. Verification quality and publication
- Record source, retrieval date, reviewer, evidence considered, limitations, and next re-check date.
- Distinguish source-confirmed facts from applicant statements and reviewer conclusions.
- Do not imply endorsement, certification, or official status by a Bar Council.
- Publish only the minimum fields separately consented to by the advocate and cleared by legal review.
- Provide correction and appeal mechanisms before any public display.

## Release checklist

A release owner must mark each item complete with evidence before enabling records:

- [ ] Written Indian legal review and approved product scope
- [ ] Privacy notice, purpose assessment, consent and withdrawal wording approved
- [ ] Applicant-facing intake and consent tested
- [ ] Encryption key configured, key custody and rotation/recovery tested
- [ ] Persistent database path and encrypted backup/restore verified
- [ ] Reviewer assignment, least privilege, MFA/strong auth and offboarding tested
- [ ] Append-only access and decision audit tested
- [ ] Retention, deletion, backup expiry and legal-hold procedures tested
- [ ] Applicant access/correction/withdrawal/grievance/appeal tested
- [ ] Human quality review and source re-check process documented
- [ ] Independent security review and incident-response exercise completed

## Explicit non-goals

This gate does not authorise paid lawyer referrals, lead generation, ranking, bidding, booking, payment collection, or client-lawyer matching. Those require separate legal review and product approval. It does not claim that the platform is DPDP-compliant, a regulator, or a Bar Council verification authority.
