# BharatLegal Connect — secure onboarding and verification design v1

**Status:** development implementation; encrypted intake is gated by a dedicated key and is not deployed to production  
**Applies to:** advocate onboarding, verification operations and any future professional profile workflow  
**Security posture:** fail closed; do not collect identity documents until all gates below are met

## 1. Current implemented boundary

The Connect citizen issue-preparation page and advocate profile-draft builder remain browser-only and do not submit their contents to the backend. A separate signed-in advocate application workflow is now implemented on the development branch:
- `/account` provides sign-in for existing accounts; public registration remains disabled.
- `/advocate-application` accepts a minimal professional-information application with versioned consent.
- The application module encrypts the complete applicant payload before database storage using the dedicated `BHARATLEGAL_ADVOCATE_DATA_ENCRYPTION_KEY`. No applicant name, enrolment number, location or practice fields are stored in plaintext columns.
- Applicant status is scoped to the authenticated account. Withdrawal clears the encrypted active payload; limited audit metadata remains append-only.
- Staff queue and decision routes use the shared `_require_staff` guard, including server-configured role, dedicated staff MFA key, enrolled authenticator and fresh session-bound MFA step-up.
- No identity-document uploads are accepted. The review record can capture an authoritative source/method/reference, but the software does not itself query or certify a Bar Council record.
- The new backend is development-only and is not deployed to production. Submission fails closed until the dedicated application encryption key is configured. Staff review remains unavailable until the separate staff MFA key and reviewer setup are completed.

Public directory, search ranking, matching, paid leads, referral fees, booking, chat/video, payment and public profile publication remain disabled. The internal status `verified_for_limited_purpose` is not a Bar Council decision, Certificate of Practice or endorsement.

## 2. Legal and policy gate

Before accepting an advocate application or publishing any profile, obtain a written Indian professional-conduct opinion covering:
- BCI Rule 36 and applicable State Bar Council rules, circulars and directions.
- Whether each proposed profile field and factual directory listing is permitted.
- Whether search, filtering, contact links, enquiries, appointment requests or introductions amount to advertising or solicitation.
- Prohibition/conditions around paid placement, rankings, lead fees, commissions, referral fees, reviews, testimonials and promotional claims.
- Platform disclosures, advocate responsibility, complaint handling and geographic/jurisdiction limits.

A technical feature flag is not legal approval. No public profile or contact workflow should be enabled merely because a lawyer account has been verified.

## 3. Data-minimised onboarding sequence

1. **Pre-screen:** explain the purpose, data categories, retention, recipients, correction/deletion route and that submission does not guarantee verification or publication.
2. **Consent and purpose:** capture a versioned notice acknowledgement and explicit purpose-specific consent before collecting application data. Do not bundle optional public display consent with verification consent.
3. **Minimum application:** collect only name, State Bar Council, enrolment identifier, applicant-provided practice jurisdictions and the minimum evidence necessary for the approved check. Avoid Aadhaar/PAN unless a specific lawful necessity is documented and counsel approves it.
4. **Secure evidence intake:** upload only after private object storage, encryption, malware scanning, strict MIME/size checks, short-lived upload authorisation, access logging, retention/deletion and incident response are live.
5. **Authoritative check:** verify against the issuing State Bar Council or an authorised service. A card, certificate scan or self-declaration alone is not independent confirmation.
6. **Human review:** reviewer records source, reference, check date, scope, result and any discrepancy. A second reviewer approves exceptions or adverse decisions.
7. **Decision:** use explicit states: `received`, `pending_source_check`, `needs_clarification`, `verified_for_limited_purpose`, `rejected`, `suspended`, `expired`. A verification state must never imply endorsement or recommendation.
8. **Separate publication gate:** only after legal approval, field-by-field applicant consent and a documented publication policy. Default is no public profile.
9. **Re-check and appeal:** define validity periods, source re-checks, corrections, complaints, suspension, appeal and deletion/retention rules.

## 4. Proposed domain records

All records must be tenant-isolated and access-controlled:
- `advocate_applications`: random ID, applicant user ID, state, notice version, consent timestamp, created/updated timestamps.
- `advocate_application_fields`: minimum structured fields; no unneeded identity attributes.
- `advocate_evidence`: private object key, MIME, size, SHA-256, encryption metadata, malware scan result, uploader, retention date.
- `advocate_verification_checks`: issuing authority, source method, source reference, checked-at timestamp, result, reviewer ID and evidence reference.
- `advocate_review_decisions`: decision, reason code, reviewer, second reviewer where required, timestamps.
- `advocate_publication_consents`: field-level display scope, notice version, granted/revoked timestamps.
- `advocate_verification_audit`: append-only actor/action/target/time metadata; never store raw documents, secrets or unnecessary personal data in audit text.

Use stable opaque IDs. Do not expose sequential database IDs or reveal whether another applicant exists.

## 5. Staff authentication and authorization

Current staff roles are resolved from server-side allowlists, not request payloads. The development branch now wires TOTP enrollment, password reauthentication, recovery codes, replay prevention, append-only MFA audit, and a session-bound step-up gate into the shared staff authorization function. Password login alone does not grant staff-workspace access.

Before operational records are enabled:
- Require a dedicated MFA encryption key from the hosting secret manager; do not reuse the account-session secret or document-vault key.
- Complete enrollment, confirmation, login challenge, recovery-code, lockout, reset and session-revocation flows end to end.
- A password-authenticated account session is not a staff-authorized session. Require a fresh MFA step-up stored server-side against that exact session; the step-up expires after 10 minutes and cannot be copied to another device/session.
- After MFA succeeds, rotate into a new authenticated session and invalidate the pending challenge.
- Enforce MFA in the shared staff authorization dependency so no staff route can accidentally bypass it.
- Require stronger step-up authentication for evidence export, decision reversal, staff-role changes and account recovery.
- Audit successful and failed challenges, enrollment, recovery use, resets, role changes and sensitive evidence access.
- Fail closed if the dedicated encryption key is missing, malformed or cannot decrypt existing MFA secrets. Never silently regenerate or rotate it.

The production inventory previously showed no dedicated staff MFA encryption key. The new code fails closed for staff operations when the key is absent or cannot decrypt the enrolled secret. The key must be provisioned through an approved deployment change with backup and recovery controls before staff access can be enabled. No production secrets were changed.

### Staff MFA implementation on the development branch

- `POST /api/account/staff-mfa/enroll`: staff allowlist plus current password reauthentication; returns a one-time TOTP secret and provisioning URI.
- `POST /api/account/staff-mfa/enroll/confirm`: requires password reauthentication again and a valid six-digit TOTP; enables MFA and returns ten one-time recovery codes.
- `POST /api/account/staff-mfa/verify`: accepts a fresh TOTP or one unused recovery code, atomically replaces the pre-step-up session with a new bearer token, revokes the old token, and binds the 10-minute MFA step-up to the replacement session.
- Successful enrollment confirmation performs the same session rotation after enabling MFA; the original session token is invalidated. Session expiry is preserved rather than extended by the rotation.
- `POST /api/account/staff-mfa/recovery-codes`: requires a recent staff step-up plus a fresh TOTP; replaces all previous recovery codes.
- The shared `_require_staff` guard requires the dedicated encryption key, an enabled and decryptable TOTP secret, and a recent MFA step-up on the exact session.
- Step-up expires after 10 minutes; it is not inherited by another browser/device session.
- Secret, provisioning URI and recovery-code responses are marked `Cache-Control: no-store` and `Pragma: no-cache`.
- Missing or wrong encryption key fails closed. There is intentionally no self-service MFA disable/reset endpoint; account recovery requires an audited operator procedure.

These endpoints, route-guard/authentication regression tests, Railway client-IP resolution tests, IP-wide authentication-throttling changes, staff-MFA session-rotation tests, and malformed-key failure tests have passed the Stage 5 CI suite on the development branch (510 tests, plus the read-only production route smoke test, on code commit `8c1d278ba617703496423b638bd195df9f9d8349`). They have not been deployed. The operator key custody and recovery procedure is in `docs/STAFF_MFA_KEY_CUSTODY_RUNBOOK_V1.md`. The production key was not configured in the previously inspected inventory, so staff operations remain blocked until an approved key-provisioning and recovery process exists.

## 6. Session and browser security

- Session cookie remains Secure, HttpOnly and SameSite=Lax, with opaque random bearer tokens stored only as SHA-256 digests.
- Logout revokes the current server-side session.
- A new account endpoint now supports revoking every active session for that account and clears the current cookie.
- Continue to assess CSRF protection for all cookie-authenticated state-changing endpoints. SameSite=Lax is useful defense-in-depth, not a substitute for a complete CSRF review.
- Validate Origin/Referer or use a synchroniser/double-submit CSRF token where appropriate; ensure CORS is restrictive and never combine credentialed requests with wildcard origins.
- Apply rate limits to login, MFA challenge, recovery, enrollment and reset flows; ensure shared persistent state across workers.
- Account login, registration and staff MFA enrollment/challenge/recovery now enforce both an IP+account bucket and an IP-wide bucket in shared SQLite state. Login uses a 10-attempt account bucket and 60-attempt IP bucket per 15-minute window; registration uses 5 and 15; staff MFA enrollment and recovery use 5 and 30; enrollment confirmation uses 10 and 30; staff MFA verification uses 10 and 60. A write reservation is acquired before checking counts to serialize concurrent workers. These limits are a baseline and still need operational monitoring and tuning for shared-NAT environments.
- Rate-limit client IP resolution defaults to the ASGI socket peer. An operator may set `BHARATLEGAL_TRUST_RAILWAY_X_REAL_IP=true` only when the service is exposed through Railway's public HTTP edge, no TCP proxy is configured, and all services/workloads in that Railway environment are trusted. In that mode, the app accepts exactly one syntactically valid `X-Real-IP` address; malformed or duplicate values fall back to the socket peer. It never uses `X-Forwarded-For`. Railway documents that its public edge overwrites `X-Real-IP`, while private-network and TCP-proxy traffic can bypass that sanitization. The production inventory inspected on 15 Dec 2026 showed one app service and no TCP proxy; the trust switch has not been enabled and no production configuration was changed. Revalidate the environment boundary before enabling it, and after adding any service or TCP proxy.
- Never log session tokens, passwords, TOTP codes, recovery codes, evidence contents or encryption keys.

### Login verifier hardening

Password login and staff password reauthentication use the same PBKDF2-SHA256 verification work for unknown accounts and malformed legacy verifier rows as for a normal password attempt. Login failures return the same generic message for unknown email addresses and incorrect passwords. Stored salts must decode to at least 16 bytes; malformed rows fail closed instead of producing a server error. This reduces a straightforward account-enumeration timing signal but does not replace rate limiting, abuse monitoring, or broader side-channel testing.

### Account password recovery boundary

The account API currently supports password sign-in, logout, and authenticated account-wide session revocation. It does **not** implement password reset, email verification, verified recovery-channel enrollment, recovery-token issuance, or a staff-assisted account recovery workflow. Do not describe the current session-revocation endpoint as password recovery.

Keep public registration disabled until a verified email workflow is implemented. Before adding password recovery, require single-use high-entropy reset tokens stored only as hashes, short expiry, generic responses that do not disclose whether an email is registered, database-backed rate limits, delivery through a verified channel, password policy enforcement, audit events, and revocation of every existing session after a successful reset. Do not use security questions or send passwords by email. Staff account recovery must require an independently approved identity-check procedure, dual control for privileged roles, and an append-only audit record.

## 7. Launch gates

No real applicant intake or public advocate profile until all are evidenced:
1. Written professional-conduct and privacy review.
2. Approved notice, consent, purpose, retention and deletion policy.
3. Dedicated MFA key configured with backup/restore and key-loss procedure.
4. Staff MFA enforced across every staff route and independently tested.
5. Private encrypted evidence storage, malware scanning and access logging.
6. Authoritative source access permission and reviewer SOP.
7. Append-only audit, correction/appeal and incident response.
8. Backup/restore test, tenant-isolation tests, security review and staging acceptance.

## 8. Engineering sequence

1. Keep the current browser-only preview and local export.
2. Complete session revocation, CSRF and staff MFA end-to-end regression tests.
3. Provision the dedicated MFA secret through the hosting secret manager, with backup/recovery and key-loss procedures, before staff access is enabled.
4. Add application schema and authenticated intake with no file upload initially.
5. Add evidence upload only after storage controls pass.
6. Add reviewer queue, authoritative checks, decisions and audit.
7. Reassess public display and contact features only after written legal clearance.

**Release verdict:** Connect is a useful private preparation prototype. It is not an advocate directory, verification service, referral marketplace or production onboarding system.
