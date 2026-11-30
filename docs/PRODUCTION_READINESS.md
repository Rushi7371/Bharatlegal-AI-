# Production Readiness — BharatLegal AI

Last reviewed: 30 November 2026

This checklist separates verified deployment facts from integrations that still need a live production response. A green application deployment is not proof that every external service or data workflow works.

## Verified

- [x] Latest Railway production deployment completed successfully.
- [x] Production service reports online with one running replica and no active Railway warnings or critical notifications.
- [x] GitHub Stage 5 regression workflow passed for the latest account-workspace UI change.
- [x] Public account registration is closed by default until email verification is ready.
- [x] Existing sign-in route remains implemented.
- [x] Persistent Railway volume is attached at `/app/data`.

## Must verify in production

- [ ] Open `/api/system/storage-health` and confirm `database_on_persistent_volume=true`, `database_directory_writable=true`, and whether the database file exists. Do not change the DB path or migrate data until the current database location and any SQLite WAL/SHM files are understood.
- [ ] Open `/api/courts/provider-health` and confirm authenticated eCourtsIndia partner connectivity. This is an independent third-party provider, not a Government of India API.
- [ ] Open `/api/bhashini/status`. The Bhashini user ID and pipeline ID must be configured before the integration can be treated as operational.
- [ ] Run end-to-end smoke checks on mobile and desktop after production deployment.

## Release blockers before public registration

- [ ] Implement email verification with short-lived, single-use tokens stored as hashes.
- [ ] Implement password reset with short-lived, single-use tokens stored as hashes.
- [ ] Configure a transactional email sender and test delivery, bounce/error handling and rate limits. Never place email-provider credentials in source control.
- [ ] Add tests for token expiry, replay prevention, email enumeration resistance, rate limiting and password reset session invalidation.
- [ ] Complete a security review of session lifecycle, cookie settings, CSRF protections, account throttling and recovery.
- [ ] Verify database persistence and establish a tested backup/restore procedure.

## Provider status discipline

- A configured API key is not proof of successful authentication.
- A successful Railway deployment is not proof of database persistence.
- A visible Marathi/Hindi UI is not proof that live Bhashini translation is configured.
- Do not claim court records, judgments, cause lists or statutory content are complete or official without source-level validation.
- Keep public registration disabled until all account verification and recovery checks pass.
