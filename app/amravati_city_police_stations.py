"""Amravati City public police-station directory, based on district government emergency services."""
SOURCE_URL = "https://amravati.gov.in/en/emergency-services/"
CP_SOURCE_URL = "https://home.maharashtra.gov.in/en/cp-and-sp-offices-2/"
STATIONS = [["Rajapeth","0721-2672010"],["City Kotwali","0721-2672001"],["Kholpuri Gate","0721-2678133"],["Gadge Nagar","0721-2679330"],["Nagpuri Gate","0721-2675569"],["Valgaon",""],["Frezerpur","0721-2568686"],["Nandgaon Peth","0721-2384267"],["Badnera","0721-2681300"]]
def search_amravati_city_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [{"name": name, "phone": phone, "district": "Amravati City",
                "source_url": SOURCE_URL,
                "contact_status": "published_by_amravati_district_government" if phone else "no_station_number_published"}
               for name, phone in STATIONS
               if not q or q in f"{name} {phone} Amravati City".casefold()]
    return {"district": "Amravati City", "count": len(records),
            "published_station_entries": len(STATIONS), "records": records,
            "source_urls": [SOURCE_URL, CP_SOURCE_URL],
            "notice": "Nine police-station entries are named on the Amravati District Government emergency-services page. The same page also lists Commissioner and ACP division contacts; these administrative offices are excluded from the station count. This is a partial public contact list, not a complete commissionerate station roster or live FIR/CCTNS feed. Blank numbers were not published against that station in the source."}
