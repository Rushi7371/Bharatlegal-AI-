"""Evidence-linked first-pass MSME compliance issue spotting for Maharashtra.

This module intentionally flags review areas, not legal conclusions. Rules are
versioned to the official source register and must be rechecked by a professional.
"""
from __future__ import annotations

AS_OF = "2026-12-04"

SOURCES = [
    {
        "id": "LABOUR_MINISTRY_CODES",
        "title": "Labour Codes and Central Rules",
        "authority": "Ministry of Labour & Employment, Government of India",
        "url": "https://www.labour.gov.in/offerings/schemes-and-services/details/labour-codes-gzNzQzMtQWa",
        "scope": "Central labour-code texts, implementation material, Central Rules and FAQs",
        "verified_note": "The Ministry page lists the four Labour Codes and Central Rules, 2026. The applicable commencement provisions, Maharashtra rules/notifications and establishment-specific coverage must be checked before stating an obligation.",
        "checked_on": AS_OF,
    },
    {
        "id": "DISH_MAHARASHTRA",
        "title": "Directorate of Industrial Safety and Health",
        "authority": "Industries, Energy, Labour & Mining Department, Government of Maharashtra",
        "url": "https://labour.maharashtra.gov.in/en/allied-offices/directorate-of-industrial-safety-and-health",
        "scope": "Maharashtra industrial safety, health, factory oversight and related state implementation",
        "verified_note": "The official page describes DISH's safety, health and worker-welfare role and refers to the Factories Act, 1948 and Maharashtra Factories Rules, 1963. Reconcile this state page with current commencement notifications and applicable rules before relying on legacy references.",
        "checked_on": AS_OF,
    },
    {
        "id": "MPCB_CONSENT",
        "title": "Consent under Water and Air Acts",
        "authority": "Maharashtra Pollution Control Board",
        "url": "https://www.mpcb.gov.in/en/consentmgt/water-and-air-act",
        "scope": "Consent to Establish, Consent to Operate and renewals where the activity falls within consent requirements",
        "verified_note": "MPCB states that covered industries/processes obtain Consent to Establish before establishment and Consent to Operate before operation, with renewal as applicable. Activity/category-specific applicability must be verified with MPCB.",
        "checked_on": AS_OF,
    },
    {
        "id": "MPCB_APPLICATION_DOCUMENTS",
        "title": "MPCB consent application document information",
        "authority": "Maharashtra Pollution Control Board",
        "url": "https://www.mpcb.gov.in/index.php/en/consentmgt/water-and-air-act/document",
        "scope": "Indicative supporting documents for consent applications",
        "verified_note": "MPCB lists examples including process information, industry registration, land documents, capital-investment information and pollution-control proposals. The current application and category-specific list controls.",
        "checked_on": AS_OF,
    },
    {
        "id": "UDYAM_CLASSIFICATION",
        "title": "MSME classification and Udyam information",
        "authority": "Ministry of Micro, Small & Medium Enterprises, Government of India",
        "url": "https://www.udyamregistration.gov.in/Important.aspx",
        "scope": "Micro, Small and Medium enterprise classification and official Udyam information",
        "verified_note": "The official portal shows revised investment and turnover classification limits effective from 1 April 2025. Confirm both measures and current notification before determining category.",
        "checked_on": AS_OF,
    },
    {
        "id": "GST_CBIC",
        "title": "Central GST law and registration guidance",
        "authority": "Central Board of Indirect Taxes and Customs, Government of India",
        "url": "https://cbic-gst.gov.in/",
        "scope": "CGST law, registration, notifications and official GST guidance",
        "verified_note": "Registration depends on aggregate turnover, nature and location of supplies, statutory compulsory-registration categories, exemptions and current notifications. No single turnover-only conclusion is made by this engine.",
        "checked_on": AS_OF,
    },
]

def _contains_any(text: str, terms: tuple[str, ...]) -> bool:
    value = (text or "").casefold()
    return any(term in value for term in terms)

def build_issue_map(profile: dict) -> dict:
    """Return evidence-linked review flags from explicit user facts; no legal conclusion."""
    activity = str(profile.get("business_activity", ""))
    business_type = str(profile.get("business_type", ""))
    concerns = str(profile.get("concerns", ""))
    workforce = str(profile.get("workforce", "Not specified"))
    combined = " ".join((activity, business_type, concerns))
    manufacturing = _contains_any(combined, (
        "manufactur", "factory", "fabricat", "machin", "workshop",
        "process plant", "industrial unit", "food processing", "chemical",
    ))
    pollution = _contains_any(combined, (
        "effluent", "wastewater", "waste water", "emission", "smoke",
        "boiler", "chemical", "hazardous waste", "dyeing", "plating",
        "foundry", "paint", "solvent", "pollution",
    ))
    workers_present = workforce not in {"Not specified", "Owner only"}
    ecommerce_or_interstate = _contains_any(combined, (
        "inter-state", "interstate", "outside maharashtra", "outside state",
        "e-commerce", "ecommerce", "online marketplace", "amazon", "flipkart",
    ))
    turnover_known = bool(profile.get("annual_turnover"))
    investment_known = bool(profile.get("plant_investment"))

    issues = [
        {
            "id": "gst_registration_review",
            "title": "GST registration and recurring tax compliance",
            "priority": "Review",
            "status": "Needs business facts and current tax review",
            "why_flagged": "Every business making taxable supplies should assess registration and ongoing GST obligations. Aggregate turnover, supply type, place of supply, interstate/e-commerce activity, exemptions and compulsory-registration provisions can change the result.",
            "facts_to_confirm": [
                "PAN-level aggregate turnover across India and relevant financial year",
                "Goods, services, exempt or mixed supplies",
                "Inter-State supplies, e-commerce and any compulsory-registration category",
                "Existing GST registrations and state-wise places of business",
            ],
            "source_ids": ["GST_CBIC"],
        },
        {
            "id": "udyam_classification_review",
            "title": "Udyam / MSME classification",
            "priority": "Review",
            "status": "Optional classification check",
            "why_flagged": "If the business wants to claim or verify MSME status, classification depends on both investment in plant/machinery or equipment and turnover under the current notified criteria.",
            "facts_to_confirm": [
                "Investment in plant and machinery or equipment",
                "Turnover and applicable PAN-linked enterprise data",
                "Existing Udyam registration and enterprise activity",
            ],
            "source_ids": ["UDYAM_CLASSIFICATION"],
        },
    ]

    if workers_present:
        issues.append({
            "id": "employment_labour_review",
            "title": "Wages, employment records and social security",
            "priority": "Review",
            "status": "Worker-related review indicated",
            "why_flagged": "The profile indicates a workforce. Wage, working-condition, safety, social-security and record obligations depend on worker categories, headcount, establishment type and current Central and Maharashtra implementation material.",
            "facts_to_confirm": [
                "Direct employees, contract labour, apprentices and gig/platform workers",
                "Headcount by establishment and relevant worker category",
                "Wage structure, working hours, leave and contractor arrangements",
                "Existing EPFO/ESIC registrations or coverage, if any",
            ],
            "source_ids": ["LABOUR_MINISTRY_CODES", "DISH_MAHARASHTRA"],
        })

    if manufacturing:
        issues.append({
            "id": "industrial_safety_review",
            "title": "Factory / industrial safety and establishment approvals",
            "priority": "Review",
            "status": "Manufacturing activity flagged; legal classification not determined",
            "why_flagged": "The described activity may involve a factory or other regulated industrial establishment. Legal classification and required approvals depend on the actual premises, process, power use, workforce and current applicable Central and Maharashtra rules.",
            "facts_to_confirm": [
                "Exact process and machinery used",
                "Premises layout, land use and whether power is used in the process",
                "Worker count and categories at the premises",
                "Hazardous substances, boilers, pressure equipment and material storage",
                "Existing plan approval, registration, licence and inspection records",
            ],
            "source_ids": ["LABOUR_MINISTRY_CODES", "DISH_MAHARASHTRA"],
        })

    if pollution:
        issues.append({
            "id": "environmental_consent_review",
            "title": "MPCB consent and environmental authorisations",
            "priority": "Priority review before establishing or changing operations",
            "status": "Potential emissions / effluent / waste trigger identified",
            "why_flagged": "The description mentions an activity or output that may involve pollution control. MPCB states that covered industries/processes require Consent to Establish before establishment and Consent to Operate before operation. The actual category and applicable authorisations must be determined by MPCB.",
            "facts_to_confirm": [
                "Air emissions, fuel, boiler, DG set and stack details",
                "Water consumption, effluent generation and disposal route",
                "Solid, hazardous and other waste streams",
                "Industry activity/category and capital investment",
                "Existing MPCB consents, validity, conditions and monitoring records",
            ],
            "source_ids": ["MPCB_CONSENT", "MPCB_APPLICATION_DOCUMENTS"],
        })

    return {
        "as_of": AS_OF,
        "method": "Rule-based issue spotting from supplied profile facts; not a determination of legal applicability.",
        "issues": issues,
        "source_registry": SOURCES,
        "limitations": [
            "A missing issue flag does not mean the business is exempt or compliant.",
            "No live government portal, licence register or tax account was queried.",
            "The source links are official starting points; verify the latest notification, rules, applicability and local requirements before acting.",
            "Professional review is required before treating any item as a legal obligation or compliance conclusion.",
        ],
    }
