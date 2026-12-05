# Staff authentication hardening plan

## Scope and current boundary

This document defines the security work required before BharatLegal AI enables operational advocate-verification records. It is a design and release checklist only. It does not enable applicant intake, change account roles, or alter production authentication.

Current constraints:
- Staff roles are resolved from server-side deployment allowlists.
- The staff workspace is gated by an authenticated session.
- Advocate verification APIs report that operational records are disabled.
- Public registration remains closed unless explicitly enabled.
- Do not store applicant identity documents or accept real applications until the separate verification security gate is complete.

## Required staff authentication controls

### 1. Multi-factor authentication (MFA)

- Require MFA for every administrator and advocate reviewer before staff routes or staff data can be accessed.
- Prefer TOTP authenticator-app codes; do not implement SMS as the only second factor.
- Enrolment must require a fresh password check and confirmation of a valid TOTP code.
- Generate one-time recovery codes at enrolment. Display them once, store only salted/hashed verifiers, and invalidate each code after use.
- MFA secrets must be encrypted at rest with a dedicated key held only in the hosting secret store. Never log, return, or place secrets in source control.
- Rate-limit verification and recovery attempts per account and source; use constant-time comparisons and prevent replay of a previously accepted time-step.
- Require re-authentication to disable or replace MFA. Notify the account owner through a verified channel when MFA settings change.
- Do not provide a staff bypass, default code, shared authenticator, or support override that silently disables MFA.

### 2. Staff session policy

- Keep the existing ordinary-user session policy separate from staff sessions.
- Use a shorter staff idle timeout and absolute lifetime, with server-side expiry checked on every staff request.
- Rotate the session after successful MFA and after privilege changes; revoke prior staff sessions on password/MFA reset and staff offboarding.
- Set cookies Secure, HttpOnly and SameSite=Lax (or stricter where compatible); never expose session tokens to browser JavaScript.
- Require fresh authentication for exports, role changes, MFA changes, and other sensitive actions.
- Do not rely on client-side route hiding as authorization.

### 3. Role separation and least privilege

- Administrator: platform configuration and staff administration; no routine applicant review by default.
- Advocate reviewer: only assigned cases and only the minimum fields needed for review; cannot manage users, roles, keys, retention, or platform settings.
- Resolve roles on the server from controlled deployment configuration or a future audited staff-administration process.
- Never accept role, reviewer identity, assignment, or approval status from untrusted browser fields.
- Require a second authorised person for adverse outcomes, publication permission, exceptional exports, and role changes.

### 4. Audit and monitoring

- Record successful and failed staff authentication, MFA enrolment/reset/recovery, session revocation, case access, assignment changes, decisions, exports, and deletion.
- Use append-only audit storage with restricted write/delete permissions and documented retention.
- Record actor, action, target identifier, timestamp, outcome, and request correlation ID; do not log passwords, TOTP values, recovery codes, session tokens, document contents, or full identity numbers.
- Alert on repeated MFA failures, recovery-code use, unusual access volume, bulk access attempts, and privilege changes.
- Ensure audit events cannot be edited or deleted by the same role whose actions they record.

## Implementation and test acceptance criteria

Do not enable operational records until all of the following pass in a non-production environment:

- Staff endpoints reject unauthenticated users, ordinary users, and staff without completed MFA.
- Admin and reviewer permissions are tested independently, including negative tests for every forbidden action.
- TOTP enrolment, clock-window validation, replay prevention, throttling, recovery-code one-time use, and MFA reset are tested.
- Session idle/absolute expiry, rotation, logout, password reset, MFA reset, and offboarding revoke access as intended.
- Secret encryption, key rotation, backup/restore, and loss/recovery procedures are tested without exposing secrets.
- Audit coverage is verified for reads and writes, including failed attempts and exports.
- Independent security review and incident-response exercise are completed.
- Legal/privacy review, applicant consent, retention/deletion, correction/withdrawal, and appeal workflows in the verification security gate are separately approved.

## Release rule

Until every required acceptance criterion and the existing `docs/ADVOCATE_VERIFICATION_SECURITY_GATE.md` item is evidenced as complete, keep:
- applicant intake disabled;
- operational advocate records disabled;
- public advocate profiles disabled; and
- paid referrals, lead generation, ranking, bidding, booking, payments, and client matching disabled.

This plan is not a claim of MFA availability, security certification, DPDP compliance, or official Bar Council verification status.
