# Isolated Court-Data Database: Local and Railway Runbook

## Safety boundary
The court-data engine uses a dedicated PostgreSQL database. It must not reuse the existing BharatLegal application SQLite file or any production account/matter database. The local Compose service binds only to 127.0.0.1 and uses its own named volume.

## Local setup
1. Copy `.env.court-data.example` to a local, untracked environment file and set a strong development-only password.
2. Export the variables from that file in your shell.
3. Start the isolated service: `docker compose -f docker-compose.court-data.yml up -d`.
4. Confirm health: `docker compose -f docker-compose.court-data.yml ps`.
5. Connect using host `127.0.0.1`, port `COURT_DATA_PORT`, and the local database/user values.
6. Apply the schema only after reviewing the SQL and taking a backup. The migration runner is explicit and is not called by app startup.

## Railway setup — do not do this in the production environment yet
1. Create a separate Railway PostgreSQL service in a non-production/development environment.
2. Do not attach it to, replace, or migrate the existing application database/volume.
3. Add a separate variable such as `COURT_DATA_DATABASE_URL` only to the development service/environment.
4. Confirm backups, restore procedure, region, access policy and connection limits.
5. Run migrations manually against that dedicated database after approval.
6. Keep the court-data engine feature-flagged and disabled until source permissions, tests and security review pass.

## Current status
- Local Compose definition is supplied; it has not been started or tested in this workspace.
- No PostgreSQL driver is added to application requirements yet.
- No Railway PostgreSQL service or variable has been created.
- No production database or existing user/matter data has been modified.
- Source registry remains disabled pending documented access and commercial reuse approval.

## Shutdown and reset
Stop the local database with `docker compose -f docker-compose.court-data.yml down`. Do not use `-v` unless you intentionally want to delete the local court-data volume and all local test records.


## Source approval is checked at the persistence boundary
The source registry loader maps the registry's `url` field to the database's `source_url` field. It refuses to return a source unless it is enabled, reuse permission is `permitted`, and approval evidence contains reviewer, approval date, evidence URL and expiry date. The persistence adapter repeats the approval-evidence and date checks before opening a database connection. The current registry deliberately has no approvals and all entries remain disabled.
