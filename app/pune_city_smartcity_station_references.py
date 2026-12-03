"""Pune City police station references with explicit source provenance.

The 2022 Smart City list is historical. Seven later openings were reported by
The Indian Express on 11 October 2024. Neither source is a current official
consolidated jurisdiction map or complete station roster.
"""
SOURCE_URL = "https://www.punesmartcity.in/assets/ABD/27.SMART%20CITY%20FACILITATION%20CENTRE%20%28CFC%D1%82%D0%90%D0%A9S%29.pdf"
SOURCE_NAME = "Pune Smart City Development Corporation — Smart City Facilitation Centre report"
SOURCE_DATE = "2022 (historical facility report)"
NEW_STATIONS_SOURCE_URL = "https://indianexpress.com/article/cities/pune/fadnavis-inaugurates-seven-new-police-stations-for-pune-4-for-pimpri-chinchwad-9615931/"
NEW_STATIONS_SOURCE_NAME = "The Indian Express — report on Pune City Police station inaugurations, 11 October 2024"\nAPPROVED_STATIONS_SOURCE_URL = "https://timesofindia.indiatimes.com/city/pune/state-govt-approves-new-police-stations-and-zones-in-pune-and-pimpri-chinchwad/articleshow/125964749.cms"\nAPPROVED_STATIONS_SOURCE_NAME = "The Times of India — Maharashtra government approval report, 15 December 2025"

STATIONS = [
    "Swargate Police Station",
    "Bibewadi Police Station",
    "Bharti Vidyapeeth Police Station",
    "Hadapsar Police Station",
    "Yerwada Police Station",
    "Vishrantwadi Police Station",
    "Kondwa Police Station",
    "Deccan Police Station",
    "Kothrud Police Station",
    "Chaturshringi Police Station",
    "Uttamnagar Police Station",
    "Koregaon Park Police Station",
    "Sahkarnagar Police Station",
    "Mundhwa Police Station",
    "Khadki Police Station",
    "Wanwadi Police Station",
    "Sinhgad Road Police Station",
    "Faraskhana Police Station",
    "Vishrambaug Police Station",
    "Bund Garden Police Station",
    "Market Yard Police Station",
    "Khadakmal Police Station",
    "Samarth Police Station",
    "Lashkar Police Station",
]

GOVERNMENT_APPROVED_PENDING_DEMARCATION = [\n    "Narhe Police Station",\n    "Laxminagar Police Station",\n    "Yewalewadi Police Station",\n    "Manjari Police Station",\n    "Lohegaon Police Station",\n]\n\nNEWLY_REPORTED_OPERATIONAL = [
    "Nanded City Police Station",
    "Baner Police Station",
    "Kalepadal Police Station",
    "Phursungi Police Station",
    "Kharadi Police Station",
    "Ambegaon Police Station",
    "Wagholi Police Station",
]


def search_pune_city_smartcity_station_references(query: str = "") -> dict:
    q = (query or "").strip().casefold()
    historical_matches = [name for name in STATIONS if not q or q in name.casefold()]
    reported_matches = [name for name in NEWLY_REPORTED_OPERATIONAL if not q or q in name.casefold()]\n    approved_matches = [name for name in GOVERNMENT_APPROVED_PENDING_DEMARCATION if not q or q in name.casefold()]
    stations = [
        {"name": name, "record_type": "historical_smart_city_facility_reference", "source_url": SOURCE_URL}
        for name in historical_matches
    ] + [
        {"name": name, "record_type": "media_reported_inaugurated_2024", "source_url": NEW_STATIONS_SOURCE_URL}
        for name in reported_matches
    ]
    return {
        "police_organisation": "Pune City Police",
        "district": "Pune",
        "source_name": SOURCE_NAME,
        "source_url": SOURCE_URL,
        "source_date": SOURCE_DATE,
        "additional_source_name": NEW_STATIONS_SOURCE_NAME,
        "additional_source_url": NEW_STATIONS_SOURCE_URL,\n        "approved_source_name": APPROVED_STATIONS_SOURCE_NAME,\n        "approved_source_url": APPROVED_STATIONS_SOURCE_URL,
        "count": len(stations),
        "total_reference_entries": len(STATIONS) + len(NEWLY_REPORTED_OPERATIONAL) + len(GOVERNMENT_APPROVED_PENDING_DEMARCATION),
        "historical_reference_count": len(historical_matches),
        "media_reported_inaugurated_count": len(reported_matches),\n        "government_approved_pending_demarcation_count": len(approved_matches),
        "is_complete_directory": False,
        "stations": stations,
        "notice": (
            "Combined historical facility references and seven Pune City station inaugurations "
            "reported on 11 October 2024. The 2024 entries are media-reported operational "
            "inaugurations, not a current official consolidated roster. This is not a complete "
            "jurisdiction directory; verify current station status and boundaries with Pune City Police."
        ),
    }
