"""Honest district-level coverage register for the Maharashtra police directory.

Coverage means at least one station/unit label is searchable in the current
snapshot. It does not mean every station is present, the roster is current,
or live FIR/CCTNS data is available. All 36 revenue districts are represented
by a dataset or limited discovery index; none is certified complete here.
"""
DISTRICTS = [
    ("Ahilyanagar", "official_snapshot", "District administration directory snapshot; completeness not independently established."),
    ("Akola", "official_snapshot", "Published police station directory snapshot; verify current station list."),
    ("Amravati", "official_snapshot", "City and rural datasets; separate police organisations and coverage."),
    ("Beed", "official_snapshot", "District government directory snapshot; verify current station list."),
    ("Bhandara", "official_snapshot", "Police directory snapshot; verify current station list."),
    ("Buldhana", "official_snapshot", "Police directory snapshot; verify current station list."),
    ("Chandrapur", "official_snapshot", "Police directory snapshot; verify current station list."),
    ("Chhatrapati Sambhajinagar", "official_snapshot", "City and rural datasets; not certified exhaustive."),
    ("Dhule", "official_snapshot", "Combined Dhule/Jalgaon source module; confirm district filter and jurisdiction."),
    ("Gadchiroli", "limited_snapshot", "Includes named help-centre/location entries; some entries require official confirmation."),
    ("Gondia", "official_snapshot", "Police organisational directory snapshot; verify current station list."),
    ("Hingoli", "third_party_index_only", "FIR portal filter labels from a third-party index, not an official station roster."),
    ("Jalgaon", "official_snapshot", "Combined Dhule/Jalgaon source module; confirm district filter and jurisdiction."),
    ("Jalna", "official_snapshot", "Official station selector and published contacts snapshot."),
    ("Kolhapur", "official_snapshot", "31 station-incharge entries are listed on the current Kolhapur Police page and reconcile to the Kolhapur Range published count of 31; verify contacts and operational status before use."),
    ("Latur", "official_snapshot", "Police organisational directory snapshot; verify current station list."),
    ("Mumbai City", "partial_snapshot", "The official police map names 91 stations; Mumbai Police organisational and Maharashtra Home Department pages report 93 and 94 respectively. Four additional stations were approved in December 2025, with operational status not verified in this snapshot; roster must not be marked complete."),
    ("Mumbai Suburban", "historical_snapshot", "57 historical directory entries dated 18 January 2022."),
    ("Nagpur", "official_snapshot", "Separate city and rural datasets; rural source count differs from headline count."),
    ("Nanded", "official_snapshot", "Police directory snapshot; verify current station list."),
    ("Nandurbar", "official_snapshot", "Police organisational and contact directory snapshot."),
    ("Nashik", "official_snapshot", "Separate city and rural datasets; verify current station list."),
    ("Palghar", "official_snapshot", "Published directory snapshot; verify current station list."),
    ("Parbhani", "official_snapshot", "Official station selector snapshot; verify current station list."),
    ("Pune", "partial_snapshot", "Pune Rural has 33 stations in the Kolhapur Range directory. Pune City references include a 2022 historical facility list, seven 2024 station openings reported by media, and five new stations approved by the 14 December 2025 Home Department GR with jurisdictions notified on 25 March 2026. A current consolidated operational roster is still not independently verified."),
    ("Raigad", "partial_snapshot", "28 named entries in official organisational list while the site reports 29 stations."),
    ("Ratnagiri", "official_snapshot", "Official two-page directory snapshot; verify current station list."),
    ("Sangli", "partial_snapshot", "General stations and cyber unit are separately classified; published totals may differ."),
    ("Satara", "partial_snapshot", "Six named entries only; not a complete station roster."),
    ("Sindhudurg", "official_snapshot", "Police directory snapshot; verify current station list."),
    ("Solapur", "partial_snapshot", "Solapur Rural is listed at 25 stations by the Kolhapur Range directory last updated 25 November 2026. Solapur City references include a 2024 police RTI disclosure and municipal/NIC listings, but no current consolidated city roster is verified."),
    ("Thane", "partial_snapshot", "Limited names from Thane District page across multiple police organisations."),
    ("Wardha", "official_snapshot", "Police station contact directory snapshot."),
    ("Washim", "official_snapshot", "Police directory and published contact snapshot."),
    ("Yavatmal", "official_snapshot", "Police organisational directory snapshot; verify current station list."),
    ("Dharashiv", "official_snapshot", "Police organisational directory snapshot; verify current station list."),
]


def maharashtra_police_coverage() -> dict:
    rows = [
        {
            "district": district,
            "coverage_status": status,
            "station_directory_complete": False,
            "live_fir_connected": False,
            "coverage_note": note,
        }
        for district, status, note in DISTRICTS
    ]
    return {
        "jurisdiction": "Maharashtra",
        "revenue_district_count": 36,
        "districts_represented": len(rows),
        "districts_without_any_searchable_snapshot": 0,
        "complete_station_directories": 0,
        "live_fir_connected": False,
        "districts": rows,
        "notice": (
            "All 36 revenue districts have at least one searchable directory snapshot "
            "or limited discovery index in the current catalogue. This is not 100% "
            "station coverage: no district is certified complete, some datasets are "
            "historical or third-party indexed, and Pune City and Solapur City station "
            "rosters remain gaps. No live FIR/CCTNS feed is connected."
        ),
    }
