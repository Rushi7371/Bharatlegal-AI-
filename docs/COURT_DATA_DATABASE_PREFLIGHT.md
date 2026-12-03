# Court-data database preflight

The court-data database is separate from the existing BharatLegal account and
matter database. Before connecting any service, validate the dedicated
`COURT_DATA_DATABASE_URL` with
`validate_court_data_database_config()` from
`app.court_data.database_config`.

The preflight is intentionally non-invasive:
- It requires a PostgreSQL URL with a host and database name.
- It rejects reuse of the configured generic/application database URL.
- It returns only non-secret connection metadata; it never echoes the DSN.
- It does not connect to PostgreSQL, create a database, run migrations, or
  enable court-source ingestion.

Do not add a production DSN or provision a paid database as part of this
preflight. Provisioning, backups, access controls, migrations, and source reuse
approvals remain separate release gates. The court-data API router must remain
unmounted until those gates are completed and verified.
