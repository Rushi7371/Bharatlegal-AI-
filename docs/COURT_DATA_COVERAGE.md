# Court Data Coverage Summary

The read-only backend summary in `app.court_data.coverage` reports:

- registered source count, split into currently approved and not approved;
- indexed case and reusable-document counts;
- latest verification timestamp available across cases and documents;
- failed ingestion-job count.

Only sources whose current database governance row is enabled, permitted,
reviewed, supported by HTTPS approval evidence and not expired contribute
counts. Candidate or unapproved sources remain visible as `not_approved`,
but their indexed counts and timestamps are suppressed.

The summary runs in a read-only transaction. It does not start ingestion,
change source approval, or contact a court portal. It describes the contents of
the index, not the completeness of a court's official records or live case
status. Coverage gaps should be assessed against a separately maintained,
reviewed list of intended courts and record types; this summary does not invent
that denominator.

## Authenticated API

The router factory also exposes `GET /api/court-data/coverage`. It uses the
same caller-supplied authorization callback and connection factory as the case
and document search endpoints. The endpoint is not mounted in the production
application by this change. Callers must mount it deliberately with the
application's established authentication policy and a dedicated read-only
database role. Database failures return a generic service-unavailable response;
internal connection details are not returned to clients.
