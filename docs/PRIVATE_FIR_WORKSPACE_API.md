# Private FIR records workspace API

This API provides a first-party, account-scoped workspace for FIR references and
limited case particulars that a signed-in user is authorised to handle.

## Endpoints

- `POST /api/police-fir/records` — save a record to the current account.
- `GET /api/police-fir/records` — search only the current account's records.
- `GET /api/police-fir/records/{record_id}/audit` — view access events for an owned record.
- `DELETE /api/police-fir/records/{record_id}` — delete an owned record.

Every endpoint requires the optional **Private FIR workspace storage** purpose
to be enabled in Privacy & Data Rights. Requests fail closed when consent is
missing or the notice version is stale. All database queries scope records by
the authenticated user ID. Search results are capped at 100 records.

## Data boundary

This is not a police-system connector and does not discover or import FIRs.
Users must enter records only where they have a lawful/contractual basis and
permission to process them. The form stores an access-basis note and source
provenance. Do not store complainant, victim, witness or accused names, contact
details, protected identities, sealed records or investigation-only material.
FIR contents describe allegations, not proof of guilt.

The existing uploaded-document AI analysis remains a separate request-scoped
workflow; this index does not silently persist uploaded documents. Before any
official data feed is enabled, obtain written source-authority approval and
complete field-level privacy, security, retention, redaction and audit review.
