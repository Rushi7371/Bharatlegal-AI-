"""Historically documented Pune City police facilities from Pune Smart City CFC report.

This is a non-exhaustive historical facility reference, not a current jurisdiction
map or complete list of police stations.
"""
SOURCE_URL = "https://www.punesmartcity.in/assets/ABD/27.SMART%20CITY%20FACILITATION%20CENTRE%20%28CFC%D1%82%D0%90%D0%A9S%29.pdf"
SOURCE_NAME = "Pune Smart City Development Corporation — Smart City Facilitation Centre report"
SOURCE_DATE = "2022 (document published approximately four years before 2026)"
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
    matches = [name for name in STATIONS if not q or q in name.casefold()]
    return {
        "police_organisation": "Pune City Police",
        "district": "Pune",
        "source_name": SOURCE_NAME,
        "source_url": SOURCE_URL,
        "source_date": SOURCE_DATE,
        "count": len(matches),
        "total_reference_entries": len(STATIONS),
        "is_complete_directory": False,
        "stations": [{"name": name, "record_type": "historical_smart_city_facility_reference"} for name in matches],
        "notice": "Historical, non-exhaustive list of police station facilities named in a Pune Smart City report. Not a current official station directory, jurisdiction determination, or confirmation that every facility remains operational under the same name. Verify with Pune City Police before relying on it.",
    }
