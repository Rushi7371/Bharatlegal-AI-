# Court data source governance

## Approval
A source may be activated only after a named reviewer records the legal basis and evidence for the exact proposed access and reuse. The approval record must contain reviewer, approval date, HTTPS evidence URL and expiry date. The repository registry is reviewed through a pull request; database activation is a separate administrator action using `approve_source`.

Approval is not a finding that every record on a portal is reusable. Scope, purpose, rate limits, attribution, retention, redistribution and personal-data conditions must be reviewed for the specific source and use case.

## Suspension and revocation
- `suspend_source` disables retrieval and sets permission to `review_required`. Use for a pending review, changed terms or uncertainty.
- `revoke_source` disables retrieval and sets permission to `prohibited`. Use only when rights are expressly withdrawn or reuse is otherwise prohibited.
- Both actions append an actor, reason and timestamped event to `court_data_audit` in the same transaction as the state change.
- Search queries filter on current database state. Ingestion now rechecks the current database approval and expiry immediately before writing; an old registry snapshot cannot reactivate a suspended source.

## Audit protection and administrator controls
These operations are infrastructure functions, not public endpoints. Any future administrative route must authenticate the operator, enforce a dedicated source-governance permission, record the operator identity from the trusted session, and require a reason. Do not accept actor identity from an untrusted request body.

In production, grant the application role only the minimum required privileges. In particular, grant INSERT and SELECT but not UPDATE or DELETE on `court_data_audit`; reserve governance-table writes for a narrowly scoped administrator role. Back up the audit table and monitor failed approval/revocation transactions.

## Re-approval
A suspended or revoked source must undergo fresh legal review and an explicit approval action. A registry edit alone must not restore access. Expired approvals fail closed. No migration, source approval or ingestion is run automatically at application startup.

## Operational boundaries
No CAPTCHA bypass, access-control circumvention, credential sharing, restricted/sealed record collection or indiscriminate personal-data harvesting. Public visibility alone is not proof of automated retrieval, storage, indexing or commercial redistribution rights.
