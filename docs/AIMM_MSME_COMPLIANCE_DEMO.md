# AIMM 2026 — MSME Legal Compliance Demo

## Purpose
A focused BharatLegal AI workflow for a Maharashtra MSME to receive a preliminary legal/compliance issue map. This is a product demonstration for the AIMM 2026 Industry & Society positioning.

## User flow
1. Open `/msme-compliance` from the separate workspace navigation entry.
2. Select one of the 36 Maharashtra districts, business type, approximate workforce and output language.
3. Describe business activity and optional compliance concerns.
4. The backend requires a signed-in account and a current affirmative `ai_processing` privacy preference before calling the configured AI provider.
5. The user receives a preliminary assessment with applicability questions, indicative records, a verification plan and professional-review checklist. The page supports copy and print.

## Backend
- `POST /api/msme-compliance/assessment`
- Validates district and language.
- Uses the existing `_require_privacy_consent` gate and `ask_model` provider abstraction.
- Does not save the business profile or assessment as a matter.
- Does not claim live government portal access or source retrieval.

## Safety and accuracy boundaries
- This is an AI-generated preliminary issue map, not legal advice, a compliance certificate or a complete compliance register.
- The prompt forbids invented statute citations, section numbers, circulars, URLs, forms, fees and deadlines.
- The assessment identifies potential issue areas and official authorities for verification; the current implementation does not perform a live lookup of those authorities.
- Users must verify current applicability and requirements with official authorities and qualified professionals.
- Users are warned not to enter personal identifiers, confidential client information or trade secrets.
- No claim of DPDP certification or production legal accuracy is made.

## Verification
Run:
```bash
python -m unittest tests.test_msme_compliance tests.test_msme_compliance_page -v
```

The demo should be evaluated with representative MSME scenarios and professional review before being described as validated or production-ready.
