"""Sangli district police station directory transcribed from Sangli Police's official site.

The official site lists 25 general police stations under six subdivisions and a
separately named Sangli Cyber Police Station. The Kolhapur Range jurisdiction
page independently reports 25 Sangli police stations.
"""
SOURCE_URL = "https://www.sanglipolice.gov.in/"
RANGE_SOURCE_URL = "https://kolhapurrange.mahapolice.gov.in/en/about/jurisdiction-map"
SUBDIVISIONS = {
    "Sangli": ["Sangli City", "Sangli Rural", "Vishrambag", "Sanjaynagar"],
    "Miraj": ["Miraj Rural", "Miraj City", "Mahatma Gandhi Chouk", "MIDC Kupwad"],
    "Tasgaon": ["Tasgaon", "Palus", "Kundal", "Bhilawadi"],
    "Islampur": ["Islampur", "Shirala", "Kokrud", "Kurlap", "Ashta", "Kasegaon"],
    "Vita": ["Vita", "Atpadi", "Chinchani Wangi", "Kadegaon"],
    "Jath": ["Jath", "Umadi", "Kavathemahankal"],
}
def search_sangli_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = []
    for subdivision, stations in SUBDIVISIONS.items():
        for name in stations:
            records.append({
                "name": name, "district": "Sangli", "subdivision": subdivision,
                "record_type": "police_station", "phone": None, "email": None,
                "source_url": SOURCE_URL,
                "verification_status": "official_sangli_police_site_station_navigation",
            })
    records.append({
        "name": "Sangli Cyber Police Station", "district": "Sangli",
        "subdivision": None, "record_type": "cyber_police_station",
        "phone": None, "email": None, "source_url": SOURCE_URL,
        "verification_status": "official_sangli_police_site",
    })
    records = [r for r in records if not q or q in " ".join(
        str(r.get(k) or "") for k in ("name", "district", "subdivision", "record_type")
    ).casefold()]
    return {
        "district": "Sangli", "count": len(records), "records": records,
        "source_urls": [SOURCE_URL, RANGE_SOURCE_URL],
        "official_station_count": 25,
        "official_station_count_source": RANGE_SOURCE_URL,
        "notice": (
            "Sangli Police's official site lists 25 police stations under six subdivisions "
            "and separately lists Sangli Cyber Police Station. The Kolhapur Range page "
            "independently reports 25 Sangli police stations. Individual station phone "
            "numbers and emails are not inferred or filled unless verified from each "
            "official station page."
        ),
    }
