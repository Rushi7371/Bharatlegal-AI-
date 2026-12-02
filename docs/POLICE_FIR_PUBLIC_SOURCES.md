# Police & FIR public-source module

## Maharashtra pilot

BharatLegal AI now exposes a Police & FIR workspace and a public source
catalogue at `GET /api/police-fir/sources`. The workspace links to the official
Maharashtra published-FIR search, the citizen-services portal, Maharashtra
Police, and the National Digital Police Portal.

The Maharashtra published-FIR portal currently states that the search start
date must be after 1 January 2017 and that the selected date interval must be
less than 90 days. Users complete the search on the official portal.

## Deliberate access boundary

This release is a portal directory, not an automated FIR ingestion connector.
It does not scrape pages, download FIRs, access internal CCTNS systems, collect
complainant/victim/witness/accused personal data, or expose investigation
records. The public CCTNS-facing service boundary is not treated as an open API.

Before automated ingestion is considered, obtain written source-authority
permission, document the permitted fields and purposes, establish a privacy and
retention assessment, and implement source-specific redaction and audit controls.
Sensitive FIRs and protected identities must remain excluded. An FIR records
allegations and must never be represented as proof of guilt.

## Official portals

- Maharashtra published FIRs: https://citizen.mahapolice.gov.in/citizen/mh/PublishedFIRs.aspx
- Maharashtra Police citizen services: https://citizen.mahapolice.gov.in/
- Maharashtra Police: https://www.mahapolice.gov.in/
- National Digital Police: https://digitalpolice.gov.in/
