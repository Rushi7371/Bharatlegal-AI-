"""Pune City station references with source and operational-status provenance."""
SOURCE_URL = "https://www.punesmartcity.in/assets/ABD/27.SMART%20CITY%20FACILITATION%20CENTRE%20%28CFC%D1%82%D0%90%D0%A9S%29.pdf"
SOURCE_NAME = "Pune Smart City Development Corporation — Smart City Facilitation Centre report"
SOURCE_DATE = "2022 (historical facility report)"
NEW_STATIONS_SOURCE_URL = "https://indianexpress.com/article/cities/pune/fadnavis-inaugurates-seven-new-police-stations-for-pune-4-for-pimpri-chinchwad-9615931/"
NEW_STATIONS_SOURCE_NAME = "The Indian Express — Pune City station inaugurations, 11 October 2024"
APPROVED_STATIONS_SOURCE_URL = "https://timesofindia.indiatimes.com/city/pune/state-govt-approves-new-police-stations-and-zones-in-pune-and-pimpri-chinchwad/articleshow/125964749.cms"
APPROVED_STATIONS_SOURCE_NAME = "Maharashtra Government Home Department GR, 14 December 2025"\nJURISDICTION_UPDATE_SOURCE_URL = "https://www.thebridgechronicle.com/amp/story/pune/maharashtra-approves-new-police-stations-pune-agn97"\nJURISDICTION_UPDATE_SOURCE_NAME = "The Bridge Chronicle — report on 25 March 2026 jurisdiction notification"

STATIONS = [
    "Swargate Police Station", "Bibewadi Police Station", "Bharti Vidyapeeth Police Station",
    "Hadapsar Police Station", "Yerwada Police Station", "Vishrantwadi Police Station",
    "Kondwa Police Station", "Deccan Police Station", "Kothrud Police Station",
    "Chaturshringi Police Station", "Uttamnagar Police Station", "Koregaon Park Police Station",
    "Sahkarnagar Police Station", "Mundhwa Police Station", "Khadki Police Station",
    "Wanwadi Police Station", "Sinhgad Road Police Station", "Faraskhana Police Station",
    "Vishrambaug Police Station", "Bund Garden Police Station", "Market Yard Police Station",
    "Khadakmal Police Station", "Samarth Police Station", "Lashkar Police Station",
]

NEWLY_REPORTED_OPERATIONAL = [
    "Nanded City Police Station", "Baner Police Station", "Kalepadal Police Station",
    "Phursungi Police Station", "Kharadi Police Station", "Ambegaon Police Station",
    "Wagholi Police Station",
]

GOVERNMENT_APPROVED_STATIONS = [
    "Narhe Police Station", "Laxminagar Police Station", "Yewalewadi Police Station",
    "Manjari Police Station", "Lohegaon Police Station",
]


def search_pune_city_smartcity_station_references(query: str = "") -> dict:
    q = (query or "").strip().casefold()
    historical = [n for n in STATIONS if not q or q in n.casefold()]
    inaugurated = [n for n in NEWLY_REPORTED_OPERATIONAL if not q or q in n.casefold()]
    approved = [n for n in GOVERNMENT_APPROVED_STATIONS if not q or q in n.casefold()]
    stations = (
        [{"name": n, "record_type": "historical_smart_city_facility_reference", "source_url": SOURCE_URL} for n in historical]
        + [{"name": n, "record_type": "media_reported_inaugurated_2024", "source_url": NEW_STATIONS_SOURCE_URL} for n in inaugurated]
        + [{"name": n, "record_type": "government_approved_jurisdiction_updated_2026", "source_url": JURISDICTION_UPDATE_SOURCE_URL} for n in approved]
    )
    return {
        "police_organisation": "Pune City Police",
        "district": "Pune",
        "source_name": SOURCE_NAME,
        "source_url": SOURCE_URL,
        "source_date": SOURCE_DATE,
        "additional_source_name": NEW_STATIONS_SOURCE_NAME,
        "additional_source_url": NEW_STATIONS_SOURCE_URL,
        "approved_source_name": APPROVED_STATIONS_SOURCE_NAME,
        "approved_source_url": APPROVED_STATIONS_SOURCE_URL,\n        "jurisdiction_update_source_name": JURISDICTION_UPDATE_SOURCE_NAME,\n        "jurisdiction_update_source_url": JURISDICTION_UPDATE_SOURCE_URL,
        "count": len(stations),
        "total_reference_entries": len(STATIONS) + len(NEWLY_REPORTED_OPERATIONAL) + len(GOVERNMENT_APPROVED_STATIONS),
        "historical_reference_count": len(historical),
        "media_reported_inaugurated_count": len(inaugurated),
        "government_approved_pending_demarcation_count": len(approved),\n        "government_approved_jurisdiction_updated_count": len(approved),
        "is_complete_directory": False,
        "stations": stations,
        "notice": (
            "Combined 2022 historical facility references, seven stations reported inaugurated in "
            "2024, and five stations approved by the Maharashtra government in December 2025. "
            "The five approved stations were awaiting final jurisdiction demarcation in the cited "
            "report; do not treat them as operational. This is not a complete current jurisdiction "
            "directory; verify current station status and boundaries with Pune City Police."
        ),
    }
