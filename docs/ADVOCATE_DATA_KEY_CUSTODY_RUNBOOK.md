# Advocate application encryption key custody runbook

**Status:** operator procedure only; no key has been generated or provisioned by this document.  
**Variable:** `BHARATLEGAL_ADVOCATE_DATA_ENCRYPTION_KEY`  
**Purpose:** encrypt advocate application fields before they are stored in the account database.

## Non-negotiable controls

- Use a dedicated Fernet key. Do not reuse the staff-MFA key, session secret, document-vault key, API key or a developer password.
- Generate one key per environment and keep it stable. Existing application records cannot be decrypted if the matching key is lost.
- Store the key only in the target Railway environment's secret-variable store and an independently recoverable, access-controlled encrypted secrets vault.
- Never commit, chat, screenshot, log or paste the key into tickets. Record only the variable name, environment, custodian roles and vault reference.
- Do not enable application submission until the key is escrowed and the restore procedure has been tested.
- Do not enable staff review until the separate staff-MFA key is provisioned and a reviewer can complete a fresh MFA step-up.

## Generate on a trusted operator workstation

Run locally in a trusted Python environment with the project's `cryptography` dependency:

```powershell
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode('ascii'))"
```

Treat the output as a production secret. Do not send it through ChatGPT or source control. Escrow it before provisioning.

Validate a key locally without printing it:

```powershell
python -c "import os; from cryptography.fernet import Fernet; Fernet(os.environ['BHARATLEGAL_ADVOCATE_DATA_ENCRYPTION_KEY'].encode('ascii')); print('Fernet key format: valid')"
```

## Staging validation

1. Generate and escrow a staging-only key.
2. Provision it only in the isolated staging environment.
3. Submit a test advocate application and confirm the stored database value is ciphertext, not plaintext.
4. Confirm the applicant can read only their own status.
5. Confirm staff review returns 403 without a staff role and fresh MFA step-up.
6. Confirm an authorised reviewer can read the record, record a source and method, and create an append-only audit event.
7. Confirm withdrawal clears the encrypted payload from the active record while retaining only minimal audit metadata.
8. Restore a staging database backup together with the matching staging key and confirm existing ciphertext remains decryptable.

## Production launch gate

Production submission remains unavailable while this variable is absent. Before provisioning, confirm key escrow, a tested recovery custodian, protected database backups, retention/deletion policy, privacy notice, incident process, and a reviewed operational workflow. Production provisioning and deployment require a separate explicit approval.

## Key loss or rotation

- If the key is missing, restore the exact escrowed key; do not generate a replacement.
- If the key is lost after records have been encrypted and no escrow copy exists, those records are unrecoverable.
- Routine in-place rotation is not implemented. Do not replace the active key without a tested decrypt/re-encrypt migration, verified backup and rollback plan.
