# BharatLegal AI — Privacy Data Lifecycle & Erasure Engineering Plan v1

**Status:** Design and gap register only. No purge, retention job, migration or production data operation is implemented by this document.
**Basis:** Current repository README and privacy/document-vault implementation on the development branch.
**Release boundary:** No production changes are authorised.

## 1. Current verified behaviour

The Privacy Centre lets signed-in users read the notice, manage purpose preferences and submit access, correction, erasure or grievance requests. Users can download an account-scoped JSON export of account details, matters, privacy preferences and privacy request history.

Operator APIs support privacy-request review, an incident register, retention-inventory metadata and matter-level legal holds. Request states are `received → verified → in_review → resolved/rejected`; terminal states cannot be reopened, and resolution/rejection requires a written note. Audit records are protected against ordinary update/delete.

These are request and review workflows, not automatic data-rights execution. Retention inventory records policy metadata only; it does not execute deletion. The JSON export excludes third-party copies, transient logs and backups.

The document vault's soft delete blocks ordinary listing and download but does not physically remove encrypted bytes from SQLite. Physical purge, backup expiry and retention automation are not implemented. The current legal hold blocks document soft-delete only; it does not cover matter deletion, third-party copies or backups.

Consent gates can prevent future processing at selected application boundaries. They cannot recall information already sent to AI, court-data or translation providers, and do not control provider-side retention.

## 2. Critical design decision

Do not implement a generic account-delete operation or a timer that purges every record older than an arbitrary number of days. Legal matter material may be subject to confidentiality, litigation, statutory retention duties, legal holds, security investigations and user instructions. Retention periods must be approved by the data controller's legal/privacy owner per data category and purpose before they are encoded.

Distinguish account closure, withdrawal of optional processing preference, verified access/correction/erasure request, document soft deletion, matter closure/deletion, legal hold preservation, expiry of operational logs and temporary artifacts, backup expiry and provider-side copies. These events have different effects and must not be conflated.

## 3. Data inventory required before coding

Build and approve a field-level inventory with data owner, purpose, storage location, processors, sensitivity, access roles, lawful basis, retention trigger, approved period, hold behaviour, deletion method, backup expiry and evidence of completion.

Inventory at minimum:
1. Account identity, email, password verifier, sessions and authentication throttles.
2. Privacy notice versions, purpose preferences and consent history.
3. Matters, saved cases, matter-sharing grants and audit events.
4. Uploaded documents, extracted text, derived OCR, translations and generated outputs.
5. Advocate application data and staff verification records, if separately enabled.
6. Privacy requests, incident records, operator notes and their audit history.
7. AI prompts/responses and provider request identifiers, if persisted.
8. Application, infrastructure, email and security logs.
9. Backups, snapshots, exports and local temporary files.
10. Third-party AI, court-data, Bhashini and email-provider records.

Do not assume every category is currently persisted. Mark each category confirmed, not present or unknown and verify against schema, routes and provider contracts.

## 4. Required lifecycle model

Use explicit, auditable states rather than deleting records directly in a user-facing request handler:

`active → deletion_requested → verified → approved_or_rejected → scheduled → purged`

A legal hold must suspend only the affected data scope and record authority, scope, start time, reviewer and release evidence. A hold must not silently preserve unrelated categories indefinitely.

For an erasure request:
1. Verify requester control and define the exact data subjects/categories in scope.
2. Identify linked matters, documents, shares, exports, audit records, processors and backup copies.
3. Identify applicable retention duties, legal holds, security/integrity needs and third-party constraints.
4. Record category-by-category approve/reject/defer decisions with reason and reviewer.
5. Notify the requester of the decision and limits without disclosing another person's confidential information.
6. Execute approved deletion through a controlled worker with idempotent operations.
7. Revoke sessions and sharing grants as required by the approved scope.
8. Record completion evidence without retaining erased content itself.
9. Expire backup copies according to a separately approved schedule; do not claim immediate backup erasure if it is not technically true.
10. Track processor deletion requests and confirmations separately.

## 5. Technical requirements

### Deletion manifest and job queue
- Create a deletion manifest per approved request with immutable request reference, categories, object IDs, approval, hold checks, policy version and idempotency key.
- Store job state/retry count separately from the payload being deleted.
- Require a fresh hold check immediately before every destructive operation.
- Use bounded batches and rate limits; never run an unbounded purge inside an HTTP request.
- Make each operation idempotent and resumable after worker crash.
- Quarantine failed items for operator review; never mark a request complete on partial failure.

### Legal-hold coverage
- Extend hold scope to matters, documents, versions, derived text, exports and relevant audit evidence.
- Define hold impact on account closure, matter deletion, backup expiry and third-party deletion requests.
- Require dual control for hold placement/release where operationally feasible.
- Preserve hold authority and release reason in append-only audit.
- Do not let generic account erasure bypass a hold.

### Encrypted document purge
- Identify all database rows, versions, temporary files and derived artifacts containing the document or extracted content.
- Delete or cryptographically destroy active copies only after hold and approval checks pass.
- Preserve integrity/audit evidence using non-content identifiers and minimum metadata.
- Verify ciphertext is no longer retrievable through normal and privileged application paths.
- Account for SQLite WAL/checkpoint behaviour and filesystem/volume snapshots; row deletion alone is not proof of physical media erasure.

### Backups and restores
- Define cadence, encryption, access, off-site storage, retention, RPO and RTO before production automation.
- Enforce backup expiry independently in the backup store.
- Maintain a deletion tombstone/reconciliation ledger so restore cannot silently resurrect data erased after a backup.
- On restore, replay approved deletion tombstones and re-check active holds before admitting traffic.
- Test database and encryption-key recovery together in isolation, never against the live production volume.
- Record restore evidence without exposing keys or personal data.

### Third-party processors
- Maintain a processor register with data categories, region, retention terms, deletion API/process and confirmation evidence.
- Withdrawal of future AI/translation/court-data consent must stop new application calls at the relevant gate.
- Separately determine whether a processor supports deletion of previously submitted content and how to verify it.
- Do not promise provider deletion where contract/API does not support it.

## 6. Security and audit controls

- Separate deletion approval from execution privileges.
- Require strong operator authentication and fresh step-up for destructive administrative actions.
- Use two-person approval for high-impact whole-account or whole-matter purge.
- Rate-limit request submission and administrative review operations.
- Prevent cross-account/object-ID substitution by resolving every object through authenticated ownership and approved request scope.
- Keep audit events append-only; do not copy document contents, prompts, tokens or unnecessary personal data into audit metadata.
- Protect job manifests, backups, tombstones and restore tooling as sensitive systems.
- Alert on repeated failed purge jobs, hold conflicts, restore resurrection and unauthorised operator access.

## 7. Required staging tests

- A request for one account cannot enumerate/delete another account's objects.
- An unverified requester cannot trigger erasure.
- A held matter/document is preserved and request is not falsely marked complete.
- Hold release requires authority and creates an immutable audit event.
- Repeated job execution is idempotent.
- Worker crash/restart resumes safely.
- Partial failure remains visible and cannot produce a false completion notice.
- Soft-deleted ciphertext remains inaccessible; physical purge removes intended active-store copies.
- WAL, snapshots, backups and exports are accounted for.
- Restore applies post-backup deletion tombstones before traffic is admitted.
- Processor deletion outcomes are recorded accurately; unsupported deletion is reported as a limitation.
- Consent withdrawal prevents future processing but does not falsely claim to recall past provider submissions.
- Audit metadata contains no erased content, secrets or unnecessary personal information.
- Retention expiry never overrides a valid legal hold.
- Backup expiry and restore reconciliation are tested in an isolated environment.

## 8. Staged delivery

**Stage A — inventory and policy:** Complete schema/route/provider inventory; approve category-level retention, hold and deletion policies with legal/privacy owner.

**Stage B — non-destructive dry run:** Build a report-only planner listing candidate records and hold conflicts without changing data. Review output against synthetic data.

**Stage C — isolated staging:** Implement queue, tombstones, approval gates and purge adapter on synthetic/sanitized data. Exercise failures, retries, WAL, backup restore and key recovery.

**Stage D — independent review:** Privacy/legal review, security review, restore drill, processor review and operational runbook sign-off.

**Stage E — production:** Separate explicit approval for each production migration, secret, worker, retention policy and purge activation. Start with a narrowly scoped pilot; never enable global deletion with one switch.

## 9. Launch blockers

- Approved category-level retention schedule and legal-hold policy.
- Verified field-level data and processor inventory.
- Defined controller identity, privacy contact, lawful-basis assessment and request verification procedure.
- Encrypted off-site backups with documented RPO/RTO and tested restore.
- Restore-time deletion tombstone reconciliation.
- Hold coverage beyond document soft-delete.
- Tested physical purge and backup expiry.
- Two-person approval and fresh staff authentication for destructive actions.
- Independent legal/privacy/security review.
- User wording that distinguishes request receipt, decision, active-store purge, backup expiry and processor deletion.

## 10. Acceptance statement

The current Privacy Centre is a useful request-and-review foundation, not an automated erasure system. The safe next step is a verified inventory and policy-approved report-only deletion planner. Destructive purge must remain disabled until staging restore, legal-hold, backup and processor controls are proven.
