"""Gadchiroli Police directory snapshot based on current official announcements.

The official site exposes separate selectors for police stations, sub-police
stations and police help centres, but the selector options are not present in
the public page text available to this integration. Only individually named
locations confirmed by official announcements are included below.
"""
from __future__ import annotations

SOURCE_URL = "https://gadchirolipolice.gov.in/en"
CONTACT_SOURCE_URL = "https://gadchirolipolice.gov.in/en/about/contact"
LEGACY_DISTRICT_SOURCE_URL = "https://gadchiroli.gov.in/police-department/"

# These are named as established police stations in official Gadchiroli Police
# announcements. No station phone numbers or jurisdiction boundaries are inferred.
VERIFIED_STATIONS = [
    {
        "name": "Nelgunda",
        "district": "Gadchiroli",
        "subdivision": "Bhamragad",
        "record_type": "police_station",
        "established_date": "2025-01-30",
        "source_url": SOURCE_URL,
        "verification_status": "official_police_announcement",
        "phone": None,
        "email": None,
    },
    {
        "name": "Kawande",
        "district": "Gadchiroli",
        "subdivision": "Bhamragad",
        "record_type": "police_station",
        "established_date": "2025-03-09",
        "source_url": SOURCE_URL,
        "verification_status": "official_police_announcement",
        "phone": None,
        "email": None,
    },
]

VERIFIED_HELP_CENTRES = [
    {
        "name": "Pengunda",
        "district": "Gadchiroli",
        "subdivision": "Bhamragad",
        "record_type": "police_help_centre",
        "established_date": "2024-12-11",
        "source_url": SOURCE_URL,
        "verification_status": "official_police_announcement",
        "phone": None,
        "email": None,
    },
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
    """Search verified named Gadchiroli locations without implying completeness."""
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
        "officially_reported_new_posts_or_pomks_over_two_years": 7,
        "new_posts_or_pomks_individually_named_in_that_announcement": False,
        "source_urls": [SOURCE_URL, CONTACT_SOURCE_URL, LEGACY_DISTRICT_SOURCE_URL],
        "notice": (
            "Partial verified snapshot, not a complete Gadchiroli roster. The current "
            "Gadchiroli Police site provides separate selectors for police stations, "
            "sub-police stations and police help centres, but its selector options are "
            "not exposed in the page text used for this dataset. Nelgunda and Kawande "
            "are confirmed by official establishment announcements; Pengunda is "
            "classified only as a police help centre. The older district-administration "
            "page reports 14 police stations, 14 sub-police stations and 14 armed outposts; "
            "those historical counts are preserved separately and are not treated as a "
            "current reconciled total. Gadchiroli Police also reports seven new posts/POMKs "
            "over two years without naming all seven in that announcement. No station "
            "contacts, boundaries or additional names are inferred. No live FIR/CCTNS "
            "records are connected."
        ),
    }
