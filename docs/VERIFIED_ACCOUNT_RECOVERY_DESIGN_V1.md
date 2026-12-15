# BharatLegal AI — Verified Account Recovery Design v1

**Status:** Design specification only; not implemented or enabled.
**Scope:** Existing-account email verification and password recovery.
**Production boundary:** This document authorises no production configuration, email-provider connection, database migration, account change or deployment.

## 1. Current state and decision

The current account service supports password sign-in, secure cookie sessions, logout, account-wide session revocation and database-backed login throttling. Public registration is disabled by default. There is no password-reset or verified-channel recovery endpoint in the inspected application code.

Do not enable public registration or advertise account recovery until the complete workflow below is implemented, tested and reviewed. Do not use staff-assisted database edits or manual password replacement as a substitute.

## 2. Security objectives

- Prove control of the account's previously verified email address before changing its password.
- Avoid disclosing whether an email address belongs to an account.
- Make each recovery token unpredictable, single-use, short-lived and purpose-bound.
- Prevent replay, parallel redemption and session fixation.
- Revoke all existing sessions after a successful password change.
- Rate-limit by account identifier and source IP, with safe handling of trusted proxy metadata.
- Keep secrets and personal data out of URLs, logs, analytics and support tickets.
- Preserve an auditable event trail without storing recovery tokens or message contents.

## 3. Prerequisites — do not skip

Before implementation, select and configure an email delivery provider for a non-production environment. Define sender-domain authentication (SPF, DKIM and DMARC), delivery failure handling, abuse monitoring and provider data-processing terms.

Add a verified-email account state. Existing accounts must not be treated as email-verified merely because an email address is present in the current users table. Establish a safe verification path for existing users before allowing recovery. Do not silently mark existing addresses as verified.

Document a support fallback that does not let staff set passwords, bypass email proof or disclose whether an account exists. If an account has lost access to its verified mailbox, recovery requires a separately designed identity-proofing process and explicit legal/privacy review; it is not part of this email-only release.

## 4. Proposed user flow

1. User enters an email address on a neutral “Forgot password?” page.
2. API applies account+IP and IP-wide throttles before sending work to the delivery provider.
3. API returns the same generic response whether the account exists, is unverified, is disabled or is eligible. Avoid materially different response timing.
4. For an eligible verified account, generate a cryptographically random one-time token. Store only a keyed digest or cryptographic hash of the token, with account ID, purpose, creation time, expiry and consumed/revoked state.
5. Send a short-lived HTTPS link to the verified address. Do not include the email address, account ID or other personal data in the URL. Never log the raw token or full link.
6. The landing page must not consume the token on GET; email security scanners often prefetch links. Require an explicit password-reset POST after the user opens the page and submits a new password.
7. In one database transaction, validate token purpose, expiry, unused state and account status; update the password verifier; mark the token consumed; revoke every active session; and write a security audit event.
8. Return a confirmation that does not reveal account details. Send a separate notification to the verified email that the password was changed, without including the new password.
9. Require a fresh sign-in with the new password. Do not automatically sign in the browser that performed recovery.

## 5. Token and storage requirements

- Generate tokens with a cryptographically secure random generator and at least 256 bits of entropy.
- Store only a one-way digest of the token; never persist the raw token.
- Bind every token to a single account and a fixed purpose such as `password_reset`.
- Use a short expiry (recommended initial policy: 20 minutes), one-time consumption and server-side revocation.
- Enforce a uniqueness/active-token policy so repeated requests do not create an unbounded token backlog.
- Use constant-time digest comparison where applicable.
- Make redemption atomic under concurrent requests. Two simultaneous submissions must not both succeed.
- Do not place token values in application logs, exception messages, analytics, referrer-bearing third-party pages or audit metadata.
- Avoid storing message bodies or unnecessary delivery-provider payloads in the account database.

## 6. Abuse controls and privacy

- Use the existing dual-scope throttling pattern: per-IP+normalized-account and per-IP across accounts. Tune limits from staging evidence.
- Apply resend cooldowns and cap outstanding active tokens per account.
- Keep request responses generic and comparable for existing, missing, unverified and ineligible accounts.
- Do not send email for every repeated request; use a bounded queue and delivery backoff.
- Protect reset POST with same-origin/CSRF controls and strict request validation.
- Apply password policy consistently with account registration and staff reauthentication.
- Consider suspicious request telemetry, but do not expose whether an account exists.
- Use no third-party analytics or link-tracking pixels on recovery pages or emails.
- Do not put email addresses or tokens in query-string parameters if a fragment-based token handoff can be safely implemented; if a URL token is necessary, enforce no-referrer policy, no third-party assets and immediate client-side scrubbing after submission.

## 7. Database and audit design

A dedicated recovery-token table should contain only the minimum fields needed: token ID, user ID, token digest, purpose, created-at, expires-at, consumed-at, revoked-at and limited request metadata. Add indexes for digest lookup, user/purpose active-token queries and expiry cleanup.

Audit events should record event type, account ID when known, timestamp, coarse outcome and request correlation ID. Never record the raw token, password, full reset URL, email body or provider credentials. Ensure audit records are append-only or otherwise protected from ordinary application mutation.

Expired and consumed token cleanup must be bounded and safe. Define retention for audit metadata and delivery-provider logs before production.

## 8. Required tests

- Existing verified account request returns generic response and queues one email.
- Unknown, unverified and ineligible account requests return the same public response and do not disclose account existence.
- Malformed, expired, wrong-purpose, revoked, consumed and unknown tokens are rejected.
- A token is not consumed by an ordinary GET or email-security scanner prefetch.
- Exactly one of two concurrent redemption attempts succeeds.
- Successful reset changes the password verifier and revokes every session, including the current browser's session.
- Old password fails; new password succeeds after a fresh login.
- Repeated requests and redemption attempts are throttled at both account+IP and IP-wide levels.
- Missing email-provider configuration fails closed without exposing provider secrets.
- Provider timeout, bounce and queue failure do not leak tokens or create false success claims.
- No raw token, reset link, password or email body appears in logs, diagnostics or audit records.
- CSRF and same-origin protections cover all state-changing endpoints.
- Existing login, MFA, session-revocation and account-security tests remain green.

## 9. Rollout gates

**Gate A — design:** Approve email provider, verified-email semantics for legacy accounts, token expiry, throttling, privacy notice, retention and support process.

**Gate B — staging:** Implement behind a disabled feature flag; use test mailboxes and staging-only credentials; test all cases above; test database backup and restore; inspect logs for secret leakage.

**Gate C — independent review:** Review authentication design, email deliverability, privacy/data processing, abuse controls and recovery support operations.

**Gate D — production:** Separate explicit approval for production secrets, feature flags, migrations and deployment. Preserve public registration as disabled until both email verification and recovery are independently validated.

## 10. Explicit non-goals

This design does not implement account creation, change email addresses, recover a lost mailbox, reset staff MFA, grant staff roles, override account locks, verify legal-professional status or provide administrator impersonation. Staff MFA recovery remains governed by its separate key-custody and audited operator runbook.

## 11. Acceptance decision

Account recovery is a security-critical identity workflow. It must not be implemented as a simple email link that directly changes a password. The design above is the minimum release contract; provider selection, verified-email migration for existing accounts and operational recovery remain open decisions.
