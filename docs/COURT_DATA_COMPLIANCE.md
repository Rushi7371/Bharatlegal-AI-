# Court Data Source Compliance Register

This is an operational checklist, not legal advice. Obtain Indian legal review before production ingestion or commercial redistribution.

## Per-source approval
- [ ] Identify source owner and canonical portal/API.
- [ ] Record official terms, API policy, permitted access method and rate limits.
- [ ] Confirm whether automated retrieval is allowed.
- [ ] Separately confirm storage, indexing, derived extraction and commercial display rights.
- [ ] Confirm attribution, linking, caching, retention and deletion conditions.
- [ ] Assess personal data, children, sealed proceedings and court-specific restrictions.
- [ ] Document lawful purpose, notice, grievance and applicable DPDP obligations/commencement.
- [ ] Document encryption, access roles, audit, backup and incident controls.
- [ ] Record reviewer, approval date, evidence and review expiry.
- [ ] Enable only after approval is recorded.

## Engineering controls
1. Sources disabled by default; permission defaults to review_required.
2. Block ingestion unless permission is explicitly permitted.
3. Block restricted, sealed and protected records.
4. Preserve provenance and content hashes for each record/version.
5. Separate source documents from extracted text and derived analysis.
6. Minimise personal information to approved purposes.
7. Provide correction, takedown and source-removal workflows.
8. Stop on access-denied, CAPTCHA or unexpected authentication responses.
9. Never commit credentials or log secrets.
10. Periodically review permissions and disable withdrawn access.

## Copyright note
Copyright Act section 52(1)(q)(iv) may apply to judgments/orders, but does not automatically grant rights over private databases, editorial headnotes, proprietary annotations, portal software or restricted data. Review each source and use.

All initial sources remain review_required and disabled. No production ingestion is authorised by this scaffold.
