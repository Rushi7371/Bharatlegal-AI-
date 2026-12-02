# Court Data Freshness

## Meaning

Freshness is the age of the last successful authorised verification recorded in
`last_verified_at`. It measures the indexed record's retrieval age only. It
does not confirm the current procedural status of a case or whether a newer
order exists on a court portal.

## Evaluator

`app.court_data.freshness` provides a deterministic, source-specific evaluator.
An operator supplies a `FreshnessPolicy` with a positive `max_age_hours`.
The engine returns one of:

- `fresh`: last verification is within the configured age threshold.
- `stale`: last verification exceeds the configured age threshold.
- `never_verified`: no verification timestamp exists.
- `unknown`: timestamp is malformed or lacks timezone information.
- `unavailable`: the policy is disabled.

The evaluator does not set source permissions, start ingestion, or contact court
websites. It does not choose refresh intervals. Thresholds must be approved by
the data-operations owner after source terms, rate limits and operational
capacity have been reviewed. Until then, no threshold should be presented as an
official source SLA.

## User-facing presentation

Display the status together with the retrieval timestamp and source link.
Use wording such as “Last verified 12 hours ago”. Never label indexed records
as “live” based solely on this freshness result. A stale or unknown record
should prompt the user to verify against the linked official source.
