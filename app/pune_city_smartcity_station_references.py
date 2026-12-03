"""Historically documented Pune City police facilities from Pune Smart City CFC report.

This is a non-exhaustive historical facility reference, not a current jurisdiction
map or complete list of police stations.
"""
SOURCE_URL = "https://www.punesmartcity.in/assets/ABD/27.SMART%20CITY%20FACILITATION%20CENTRE%20%28CFC%D1%82%D0%90%D0%A9S%29.pdf"
SOURCE_NAME = "Pune Smart City Development Corporation — Smart City Facilitation Centre report"
SOURCE_DATE = "2022 (historical facility report)"
NEW_STATIONS_SOURCE_URL = "https://indianexpress.com/article/cities/pune/fadnavis-inaugurates-seven-new-police-stations-for-pune-4-for-pimpri-chinchwad-9615931/"
NEW_STATIONS_SOURCE_NAME = "The Indian Express — report on Pune City Police station inaugurations, 11 October 2024"
NEWLY_REPORTED_OPERATIONAL = [
    "Nanded City Police Station",
    "Baner Police Station",
    "Kalepadal Police Station",
    "Phursungi Police Station",
    "Kharadi Police Station",
    "Ambegaon Police Station",
    "Wagholi Police Station",
]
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


def search_pune_city_smartcity_station_references(query: str = "") -> dict:
    q = query.strip().casefold()
    historical_matches = [name for name in STATIONS if not q or q in name.casefold()]\n    reported_matches = [name for name in NEWLY_REPORTED_OPERATIONAL if not q or q in name.casefold()]
    return {
        "police_organisation": "Pune City Police",
        "district": "Pune",
        "source_name": SOURCE_NAME,
        "source_url": SOURCE_URL,
        "source_date": SOURCE_DATE,
        "count": len(matches),
        "total_reference_entries": len(STATIONS),
        "is_complete_directory": False,
        "stations": ([{"name": name, "record_type": "historical_smart_city_facility_reference", "source_url": SOURCE_URL} for name in historical_matches] +\n                    [{"name": name, "record_type": "media_reported_inaugurated_2024", "source_url": NEW_STATIONS_SOURCE_URL} for name in reported_matches]),
        "notice": "Combined historical facility references and seven Pune City station inaugurations reported on 11 October 2024. The 2024 entries are media-reported operational inaugurations, not a current official consolidated roster. This is not a complete jurisdiction directory; verify current station status and boundaries with Pune City Police.",
    }
