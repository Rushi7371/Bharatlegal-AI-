# Staff MFA encryption key custody and recovery runbook v1

**Status:** operator procedure; no production key has been generated or provisioned by this runbook  
**Scope:** `BHARATLEGAL_STAFF_MFA_ENCRYPTION_KEY` used to encrypt staff TOTP secrets  
**Production state at last read-only inspection (15 Dec 2026):** variable absent; staff routes must remain fail-closed

## 1. Non-negotiable rules

- Use a dedicated Fernet key. Never reuse `BHARATLEGAL_SESSION_SECRET`, the document-vault key, an API key, or a developer password.
- Generate one key for the target environment and keep it stable. Existing encrypted TOTP secrets become unreadable if the key is lost or replaced.
- Store the active key in the Railway environment's secret-variable store. Keep a separately recoverable copy in the organisation's approved encrypted secrets vault with restricted, audited access.
- Do not commit the key, place it in `.env.example`, paste it into source control, chat, tickets, screenshots, shell logs, or monitoring output.
- Do not enable staff operations until key custody, recovery, staging validation, and the deployment approval are complete.
- Never create a replacement key just because the service reports a decryption/configuration error.

## 2. Generate a key on a trusted operator workstation

Run locally in a trusted Python environment that has the project's `cryptography` dependency:

```powershell
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode('ascii'))"
```

The command prints a single Fernet key. Treat the output as a production secret immediately. Do not send it to ChatGPT or paste it into a repository file. If the key is exposed, discard it before it is provisioned and generate a new one.

Validate its format locally without printing it again:

```powershell
python -c "import os; from cryptography.fernet import Fernet; k=os.environ['BHARATLEGAL_STAFF_MFA_ENCRYPTION_KEY']; Fernet(k.encode('ascii')); print('Fernet key format: valid')"
```

For this validation command, set the variable only in the current trusted local process/session; clear it when finished. Never store it in a persistent user-level environment variable.

## 3. Custody and escrow before provisioning

1. Identify the primary operator and a second authorised recovery custodian.
2. Store the key in the approved encrypted secrets vault; restrict read access to the minimum named operators and enable access auditing.
3. Confirm the escrow copy can be retrieved by the recovery custodian using the documented break-glass process.
4. Record the key's environment, creation date, custodian roles, and vault reference only. Do not record the key itself in the change ticket.
5. Ensure a protected backup of the account database exists before enabling MFA for real staff. The encrypted TOTP rows and the key are a coupled recovery set; protect both.

## 4. Staging validation

Before any production change:

1. Use a separate staging environment and a staging-only key. Never reuse the production key in staging.
2. Provision the staging key through that environment's secret manager.
3. Deploy only after approval for the staging change.
4. Confirm a designated staff test account can enroll, confirm a TOTP, receive recovery codes once, complete a fresh MFA challenge, and access only the intended staff workspace.
5. Confirm the pre-step-up session token is invalidated after successful MFA and the replacement session carries a 10-minute step-up.
6. Confirm invalid/missing keys fail closed and no key, TOTP secret, provisioning URI, or recovery code appears in logs or diagnostic responses.
7. Restore the staging database and the matching staging key together into an isolated test environment; verify that the enrolled TOTP secret can still be decrypted and staff MFA works.
8. Record evidence of the restore drill without recording any secret or recovery code.

## 5. Production change checklist

Production provisioning is a separate, explicitly approved change. Before proceeding, confirm:

- The exact target is the production environment and the intended web service.
- The live service has no TCP proxy and its ingress is through Railway's public HTTP edge.
- All services/workloads in the same Railway environment are trusted; any future same-environment service addition requires re-review.
- The key is already escrowed and independently retrievable.
- The database backup/restore procedure and key-recovery pair have been tested.
- A maintenance/rollback plan and operator availability are agreed.
- The user/operator has explicitly approved setting the production variable and deploying/restarting the service.

Set `BHARATLEGAL_STAFF_MFA_ENCRYPTION_KEY` through Railway's secret-variable UI. Never send the value through a chat or source-control workflow. Apply the change only under the approved deployment plan. This runbook does not authorise that change by itself.

## 6. Key loss, replacement, and rotation

- **Key missing:** staff endpoints must fail closed. Restore the exact key from the approved escrow; do not generate a new one.
- **Key suspected compromised:** treat as a security incident. Restrict staff access, preserve audit evidence, obtain an approved migration plan, and assess whether all encrypted TOTP secrets must be re-enrolled.
- **Key lost and no backup:** encrypted TOTP secrets cannot be recovered. Follow an independently approved staff identity-verification and MFA reset/re-enrollment process; do not edit database ciphertext manually.
- **Routine rotation:** not currently implemented. Do not replace the variable in place. A safe rotation requires a tested migration that decrypts each existing secret with the old key, re-encrypts it with the new key, validates row counts and decryptability, preserves rollback access, and changes the active key only after the migration and backup are verified.
- Keep old key material in escrow until all rows are confirmed migrated and the rollback window has closed under an approved retention policy.

## 7. Operational verification and incident response

- The current application validates that the configured value is a Fernet key and fails closed if missing or malformed.
- Staff authorization also fails closed if an enrolled secret cannot be decrypted.
- Never add a health endpoint that returns the key, a hash of the key, encrypted secret contents, or whether a specific staff member is enrolled.
- On unexpected MFA failures, inspect configuration presence, deployment version, and audit event metadata first. Do not log or expose secrets while troubleshooting.
- Revoke affected staff sessions and use the audited operator process for any staff recovery. Do not use direct SQL edits to bypass the MFA controls.

## 8. Current deployment boundary

The last read-only Railway inventory (15 Dec 2026) showed one production application service, no TCP proxy, and no dedicated staff MFA encryption variable. No production secret or infrastructure changes were made. The code branch includes the fail-closed staff MFA workflow, but staff access remains unavailable until the key is provisioned through an approved change and the recovery drill passes.
