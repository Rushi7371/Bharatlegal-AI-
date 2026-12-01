# Matter collaboration

BharatLegal AI supports account-to-account sharing of matter records.

## Roles

- **Owner**: the account that created the matter. Only the owner can grant, inspect, or revoke shares and delete the matter.
- **Editor**: can see the shared matter in their cloud matter list and update its matter record.
- **Viewer**: can see the shared matter in their cloud matter list. Matter updates are rejected with HTTP 403.

## Sharing rules

- A share can be granted only by the matter owner.
- The recipient must already have a BharatLegal account. Public registration remains paused until email verification is implemented.
- Sharing is by the recipient's existing account email, not a public link.
- Revocation is immediate for matter listing and write access on subsequent requests.
- Grant and revoke events are recorded in an append-only share audit table.
- Re-granting a previously revoked share reactivates it and updates the role.

## API

- `POST /api/matters/{matter_id}/shares` with `{"email":"existing-user@example.com","role":"viewer"}` or `editor`.
- `GET /api/matters/{matter_id}/shares` (owner only).
- `DELETE /api/matters/{matter_id}/shares/{share_id}` (owner only).
- `GET /api/matters/{matter_id}/shares/{share_id}/audit` (owner only).
- `GET /api/matters` includes owned and actively shared matter records.
- `PUT /api/matters/{matter_id}` permits owner/editor writes and rejects viewer writes.

## Current boundaries

The workspace now includes an owner-facing access modal for granting roles, listing active/revoked shares, and revoking access. This is the first collaboration layer, not a complete law-firm workspace. Matter document vault endpoints remain owner-scoped; shared users do not yet receive document upload/download permissions. Matter deletion, saved-case data, AI drafting history, billing, assignments, team invitations, and organisation-level roles are not part of this release. A web UI for managing shares is also pending. Do not share confidential client material until the complete access model and deployment have been reviewed.
