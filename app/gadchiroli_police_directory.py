"""Source-qualified snapshot of Gadchiroli police locations.

Current selector options are not exposed in the official website's page text.
Only named locations supported by official announcements or clearly labelled
secondary reporting are included. This is not a complete current roster.
"""
from __future__ import annotations

SOURCE_URL = "https://gadchirolipolice.gov.in/en"
CONTACT_SOURCE_URL = "https://gadchirolipolice.gov.in/en/about/contact"
LEGACY_DISTRICT_SOURCE_URL = "https://gadchiroli.gov.in/police-department/"
MAHARASHTRA_HOME_DEPARTMENT_SOURCE_URL = "https://cdnbbsr.s3waas.gov.in/s3a012869311d64a44b5a0d567cd20de04/uploads/2025/04/202504301672506855.pdf"
TUMARKOTHI_REPORT_SOURCE_URL = "https://indianexpress.com/article/cities/mumbai/gadchiroli-police-set-up-new-police-station-at-tumarkothi-in-24-hours-10430705/"

VERIFIED_STATIONS = [
    {
        "name": "Nelgunda", "district": "Gadchiroli", "subdivision": "Bhamragad",
        "record_type": "police_station", "established_date": "2025-01-30",
        "source_url": SOURCE_URL, "verification_status": "official_police_announcement",
        "phone": None, "email": None,
    },
    {
        "name": "Kawande", "district": "Gadchiroli", "subdivision": "Bhamragad",
        "record_type": "police_station", "established_date": "2025-03-09",
        "source_url": SOURCE_URL, "verification_status": "official_police_announcement",
        "phone": None, "email": None,
    },
    {
        "name": "Tumarkothi", "district": "Gadchiroli", "subdivision": None,
        "record_type": "police_station", "established_date": None,
        "source_url": TUMARKOTHI_REPORT_SOURCE_URL,
        "verification_status": "secondary_report_quoting_superintendent_of_police",
        "phone": None, "email": None,
    },
]

VERIFIED_HELP_CENTRES = [
    {
        "name": "Pengunda", "district": "Gadchiroli", "subdivision": "Bhamragad",
        "record_type": "police_help_centre", "established_date": "2024-12-11",
        "source_url": SOURCE_URL, "verification_status": "official_police_announcement",
        "phone": None, "email": None,
    },
    {
        "name": "Fulnar Camp (Gunturwahi)", "district": "Gadchiroli",
        "subdivision": "Gundurwahi", "record_type": "police_assistance_centre",
        "established_date": "2025-11-23", "source_url": TUMARKOTHI_REPORT_SOURCE_URL,
        "verification_status": "secondary_report_quoting_police_officials",
        "phone": None, "email": None,
    },
]

PROPOSED_FORWARD_OPERATING_BASES = [
    "Pengunda", "Nelgunda", "Kawande", "Tumarkothi",
    "Murewada", "Bangadi", "Kuwakodi", "Binagunda",
]

OFFICIAL_CONTACTS = {
    "emergency": "112",
    "control_room": "9403801322",
    "control_room_alternate": "07132-223142",
    "cyber_crime": "1930",
    "women_helpline": "1091",
    "child_helpline": "1098",
    "senior_citizen_helpline": "1090",
    "sp_office_email": "sp.gadchiroli@mahapolice.gov.in",
    "source_url": CONTACT_SOURCE_URL,
}


def search_gadchiroli_police_directory(query: str = "") -> dict:
    """Search named Gadchiroli locations without implying completeness."""
    q = query.strip().casefold()
    all_records = [dict(row) for row in VERIFIED_STATIONS + VERIFIED_HELP_CENTRES]
    records = [
        row for row in all_records
        if not q or q in " ".join(
            str(row.get(key) or "")
            for key in ("name", "district", "subdivision", "record_type")
        ).casefold()
    ]
    return {
        "district": "Gadchiroli",
        "count": len(records),
        "records": records,
        "official_contacts": dict(OFFICIAL_CONTACTS),
        "legacy_administrative_counts": {
            "police_stations": 14,
            "sub_police_stations": 14,
            "armed_out_posts": 14,
            "source_url": LEGACY_DISTRICT_SOURCE_URL,
            "status": "older_district_administration_snapshot_not_reconciled_with_2025_additions",
        },
        "maharashtra_home_department_april_2025_snapshot": {
            "operational_ps_sps_aop_combined": 66,
            "proposed_forward_operating_bases": list(PROPOSED_FORWARD_OPERATING_BASES),
            "commissioned_by_2025_04_03": ["Pengunda", "Nelgunda", "Kawande"],
            "source_url": MAHARASHTRA_HOME_DEPARTMENT_SOURCE_URL,
            "status": "official_government_communication_april_2025_not_a_current_2026_census",
        },
        "officially_reported_new_posts_or_pomks_over_two_years": 7,
        "new_posts_or_pomks_individually_named_in_that_announcement": False,
        "source_urls": [
            SOURCE_URL, CONTACT_SOURCE_URL, LEGACY_DISTRICT_SOURCE_URL,
            MAHARASHTRA_HOME_DEPARTMENT_SOURCE_URL, TUMARKOTHI_REPORT_SOURCE_URL,
        ],
        "notice": (
            "Partial source-qualified snapshot, not a complete Gadchiroli roster. The "
            "current Gadchiroli Police site provides separate selectors for police "
            "stations, sub-police stations and police help centres, but the selector "
            "options are not exposed in the page text used for this dataset. Nelgunda "
            "and Kawande are confirmed by official establishment announcements; Pengunda "
            "is classified only as a police help centre. Fulnar Camp (Gunturwahi) is "
            "included as a police assistance centre and Tumarkothi as a police station "
            "based on a December 2025 secondary report quoting the Superintendent of "
            "Police; both entries are explicitly marked as secondary-source records "
            "pending primary-source confirmation. The Maharashtra Home Department "
            "communication dated 3 April 2025 reports 66 operational PS/SPS/AOP units "
            "combined and lists eight proposed forward operating bases, with Pengunda, "
            "Nelgunda and Kawande already commissioned by that date. These are dated "
            "historical figures, not a current 2026 census and not counts of police "
            "stations alone. The older district-administration page reports 14 police "
            "stations, 14 sub-police stations and 14 armed outposts; those older counts "
            "remain separate and unreconciled. Gadchiroli Police also reports seven new "
            "posts/POMKs over two years without naming all seven in that announcement. "
            "No station contacts or boundaries are inferred. No live FIR/CCTNS records "
            "are connected."
        ),
    }
