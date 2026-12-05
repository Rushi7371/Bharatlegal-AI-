# Staff MFA integration specification

## Release boundary

This specification is for the admin and advocate-reviewer staff roles only. It does not authorise applicant intake, public advocate profiles, marketplace features, or operational verification records.

The current MFA helper module is cryptographic building-block code only. Until the complete flow below is implemented, reviewed, tested and deployed, staff MFA is NOT enabled. Do not imply otherwise in the UI or operational policy.

## Required configuration

- A dedicated, high-entropy BHARATLEGAL_MFA_ENCRYPTION_KEY generated and stored in Railway's secret manager. It must be separate from BHARATLEGAL_SESSION_SECRET.
- A documented key backup and rotation/recovery procedure. Losing this key must not silently disable MFA or cause staff to bypass it.
- Production database backups and restore tests covering MFA state.
- No secrets, TOTP codes, recovery codes, provisioning URIs, or QR payloads in logs, analytics, URLs, or error messages.

No production key should be created or set until the operator approves the deployment and recovery procedure.

## Persistent state

Add a dedicated table keyed by user_id with:
- encrypted TOTP secret;
- status (pending or enabled);
- created, confirmed, and last-used timestamps;
- last accepted TOTP counter for replay prevention;
- failed-attempt counter and lockout expiry.

Store recovery codes as individual salted PBKDF2-HMAC-SHA256 digests, with consumed timestamp and creation timestamp. Never store plaintext recovery codes after the one-time display.

Use database transactions for all verification and consumption. A TOTP counter must be conditionally advanced atomically; recovery-code consumption must be a single conditional update. A concurrent duplicate request must not succeed twice.

## Enrollment

1. Require an authenticated account whose role is currently resolved by the server-side staff allowlist.
2. Require recent password re-authentication and rate-limit enrollment attempts.
3. Create a pending TOTP secret, encrypt it using the dedicated key, and store it with a short expiry.
4. Return the provisioning URI only to that authenticated staff member over TLS with Cache-Control: no-store; never persist it in logs.
5. Require a valid TOTP challenge before changing status to enabled.
6. Generate one-time recovery codes, store only salted digests, and show plaintext once.
7. Require explicit acknowledgement that recovery codes have been saved before completing setup.

A pending enrollment must not count as MFA enabled. Abandoned pending enrollment must expire and be safely replaceable.

## Session-issuance and legacy-session coverage (mandatory)

The current account implementation has more than one session-issuance path:
- `POST /api/account/login` issues a session after password verification.
- `POST /api/account/register` also issues a session immediately after account creation when public registration is enabled.

The registration route is currently feature-gated, but it must still be covered in the MFA integration and regression tests. Do not assume that a closed registration flag is a permanent security boundary. Any future password-reset, invitation-acceptance, OAuth, magic-link, or support-assisted account flow that can issue a session must use the same staff-MFA decision point.

The current `sessions` table stores only a token hash, user ID, expiry and creation time. It does not distinguish a staff session from a pending MFA challenge or record MFA assurance. The integration must therefore not treat an old, password-only session as MFA-complete merely because the account is now staff-allowlisted.

Required safeguards:
- Centralise session issuance behind one server-side function that resolves the account's current role and MFA policy before issuing a cookie.
- Store pending-MFA challenges separately from authenticated sessions. A pending challenge must be short-lived, single-use, rate-limited, bound to the account and purpose, and accepted only by the MFA completion endpoint.
- Never put pending challenges in the authenticated session table or let them satisfy `_current_user`, `_require_staff`, or matter/account APIs.
- On staff role assignment or MFA enforcement activation, revoke all pre-existing sessions for that account before staff access is granted. Do not silently grandfather sessions created before MFA.
- On every staff request, require an authenticated session with recorded MFA completion/assurance, enforce idle and absolute expiry server-side, and re-resolve the allowlisted role.
- Keep ordinary non-staff sessions compatible with the existing application behaviour; do not widen staff privileges based on a client field or stale role claim.
- Logout and security-sensitive changes must revoke the relevant session set, not only clear the browser cookie.

Acceptance tests must exercise both login and registration session issuance, a simulated future session-issuing flow, pre-existing staff sessions, role promotion/demotion, pending-token access attempts against every staff endpoint, and session rotation after TOTP or recovery-code success.

## Staff login and session lifecycle

- Resolve staff roles from the existing server-side email allowlists; never trust a client-supplied role.
- Non-staff account login behaviour remains unchanged.
- For staff, password verification must not create an authenticated staff session until a valid TOTP or unused recovery code is verified.
- Use a short-lived, server-side pending-MFA challenge token that cannot call staff APIs.
- After successful MFA, create a new session identifier; do not upgrade or reuse the pre-MFA token.
- Enforce staff idle and absolute expiry server-side on every authenticated request.
- Re-check current staff allowlist role on each request; role removal must invalidate existing staff sessions.
- Logout, password reset, MFA reset, role change, and offboarding must revoke all sessions for the account.
- Recovery-code use must rotate the session and notify the account owner through a verified channel once notification support exists.

## Abuse controls and audit

- Apply database-backed rate limits to password and MFA challenges, keyed by account and network source.
- Use generic failure messages that do not reveal whether a code or account state was valid.
- Add progressive lockout with a safe administrative recovery path; never add a hidden bypass.
- Append-only audit events for enrollment start/complete/cancel, successful/failed MFA, recovery-code use, reset, staff-role change, and session revocation.
- Audit records must not contain secrets, raw codes, provisioning URIs, or client matter content.
- Require a second authorised administrator for staff MFA reset or recovery when feasible; document break-glass controls and alerting.

## Acceptance tests before production

- RFC 6238 TOTP vectors pass.
- Pending enrollment cannot access staff routes.
- Staff password alone cannot create an authenticated staff session.
- Correct TOTP completes login; invalid, expired, malformed and replayed codes fail.
- Concurrent replay attempts yield exactly one success.
- Recovery codes work once only, including under concurrent requests; stored values are salted digests.
- Wrong/missing encryption key fails closed without bypass.
- Rate limits and lockouts work across multiple app workers.
- Role removal and logout revoke existing staff sessions.
- Idle and absolute session expiry are enforced server-side.
- Logs and responses do not expose secrets.
- Backup/restore and key rotation procedures are exercised in staging.
- Existing non-staff login and core app regression suites pass.

## Rollout sequence

1. Merge and test isolated cryptographic helpers.
2. Implement schema and service-layer transaction helpers behind a disabled feature flag.
3. Add pending challenge and staff login UI without changing existing production staff access.
4. Test end-to-end in a separate staging environment with test accounts and a dedicated test key.
5. Complete security review and recovery/backup drill.
6. Enable for one administrator first, verify recovery, then enrol reviewers.
7. Only after all gates pass, require MFA for every staff route and revoke legacy staff sessions.

Applicant-record storage and intake remain disabled until the separate advocate-verification security gate is also satisfied.
