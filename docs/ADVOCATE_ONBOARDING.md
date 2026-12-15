# Advocate onboarding and verification

This release adds a private advocate application workflow to BharatLegal Connect.

## Applicant flow

1. An existing signed-in BharatLegal account submits an advocate application.
2. The applicant supplies their name, Bar Council, enrollment reference/year, practice location, practice areas and an evidence reference.
3. The application is held as pending until an authorised staff member reviews it.
4. The applicant can check their own status at `GET /api/advocates/applications/me`.

Public account registration remains disabled by default. This feature does not bypass that control.

## Staff flow

- Configure reviewer identities only in Railway secret/environment variables:
  - `BHARATLEGAL_ADVOCATE_REVIEWER_EMAILS`
  - `BHARATLEGAL_ADMIN_EMAILS`
- Staff must complete the existing staff MFA enrollment and step-up flow before accessing the review queue.
- Queue: `GET /api/advocates/staff/applications?status=pending`
- Decision: `POST /api/advocates/staff/applications/{application_id}/decision`
- Audit: `GET /api/advocates/staff/applications/{application_id}/audit`
- Decisions are `approved`, `rejected`, or `needs_information`. Approved/rejected are terminal in this initial workflow.

## Verification and privacy boundaries

- A submitted enrollment number or evidence reference is an applicant claim, not proof of current bar membership.
- Staff must independently verify the enrollment with the relevant Bar Council using an authoritative channel before approval.
- The first release records a reference to evidence; it does not upload, store or expose identity-document files.
- Applications are private to the applicant and authorised staff. No public advocate directory, ranking, referral, booking, messaging, commission or payment feature is enabled.
- The decision records manual verification status only; it does not certify legal standing or create a government-recognised credential.
- Before public launch, complete privacy notice/retention review, abuse controls, staff operating procedures and independent security testing.
