"""Washim district government public police-station contact directory."""
SOURCE_URL = "https://washim.gov.in/en/important-telephone-numbers-2/"
RANGE_SOURCE_URL = "https://igpamravatirange.gov.in/about.php?lang=en"
STATIONS = [["Washim","07252-232099"],["Risod","07251-222356"],["Malegaon","07254-231253"],["Mangrulpir","07253-230333"],["Manora","07253-233229"],["Karanja","07256-222088"],["Asegaon","07253-235588"],["Ansing","07252-226034"],["Dhanj","07256-232030"],["Shirpur","07254-234003"]]

def search_washim_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {"name": name, "phone": phone, "district": "Washim",
         "source_url": SOURCE_URL, "contact_status": "published_by_district_administration"}
        for name, phone in STATIONS
        if not q or q in f"{name} {phone} Washim".casefold()
    ]
    return {
        "district": "Washim", "count": len(records),
        "published_contact_entries": len(STATIONS), "range_reported_station_count": 13,
        "records": records, "source_urls": [SOURCE_URL, RANGE_SOURCE_URL],
        "notice": "Ten station contact entries are published on the Washim District Government telephone directory. The Amravati Range website separately reports 13 police stations for Washim. These ten contact listings are not asserted to be the complete district station list; verify numbers before operational use."
    }
