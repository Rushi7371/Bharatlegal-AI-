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

The official Maharashtra portal remains a user-operated source; BharatLegal AI
does not scrape it or access internal CCTNS systems. A separate, optional server-side location catalogue and lookup adapter are
available at GET /api/police-fir/provider/catalog and
GET /api/police-fir/provider/lookup when an eCourtsIndia Partner API token is
configured. The location catalogue is cached in-process for one hour; the
provider documents the catalogue request at ₹0.05 per call. This is a third-party, non-government index lookup (availability
only), not a direct Maharashtra Police API or a complete FIR search. The lookup
is documented as free by the provider. BharatLegal AI does not yet download or
persist FIR PDFs through this adapter. Provider availability and coverage can
differ from official police records.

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


## Optional partner FIR availability lookup

- Endpoints: `GET /api/police-fir/provider/catalog` (one-hour server cache) and
  `GET /api/police-fir/provider/lookup`
- Required: FIR number and exactly one police station name (with district) or
  station code. State defaults to `MH`; year is optional when included in
  the printed FIR number.
- Configure `ECOURTSINDIA_PARTNER_API_KEY` as a server-side Railway variable.
  Never put the token in browser code or commit it to Git.
- The provider documents FIR lookup as free and the full location catalogue at
  ₹0.05 per uncached call. FIR PDF retrieval is a separate paid operation and
  is deliberately not exposed by this endpoint.
- Provider: eCourtsIndia, an independent non-government service. Its data is
  not an official police certification and an FIR is not proof of guilt.
