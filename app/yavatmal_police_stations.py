"""Yavatmal Police official organisational-structure directory."""
SOURCE_URL = "https://yavatmalpolice.gov.in/pages/organisation-structure"
STATION_LOCATOR_URL = "https://yavatmalpolice.gov.in/police-stations"
RANGE_SOURCE_URL = "https://igpamravatirange.gov.in/about.php?lang=en"
STATIONS = [["Yavatmal City","Yavatmal"],["Lohara","Yavatmal"],["Awdhutwadi","Yavatmal"],["Yavatmal Rural","Yavatmal"],["Babhulgaon","Yavatmal"],["Kalamb","Yavatmal"],["Wadgaon Jungle","Yavatmal"],["Darwha","Darwha"],["Ner","Darwha"],["Digras","Darwha"],["Arni","Darwha"],["Ladkhed","Darwha"],["Pusad City","Pusad"],["Vasant Nagar","Pusad"],["Pusad Rural","Pusad"],["Khandala","Pusad"],["Umarkhed","Umarkhed"],["Mahagaon","Umarkhed"],["Bittargaon","Umarkhed"],["Pophali","Umarkhed"],["Darati","Umarkhed"],["Pandharkawada","Pandharkawda"],["Ralegaon","Pandharkawda"],["Ghatanji","Pandharkawda"],["Wadki","Pandharkawda"],["Parwa","Pandharkawda"],["Wani","Wani"],["Maregaon","Wani"],["Shirpur","Wani"],["Mukutban","Wani"],["Patan","Wani"]]
def search_yavatmal_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [{"name": name, "subdivision": subdivision, "district": "Yavatmal",
                "source_url": SOURCE_URL, "contact_status": "station_name_listed_in_official_organisational_structure"}
               for name, subdivision in STATIONS
               if not q or q in f"{name} {subdivision} Yavatmal".casefold()]
    return {"district": "Yavatmal", "count": len(records), "published_station_count": len(STATIONS),
            "range_reported_station_count": 31, "records": records,
            "source_urls": [SOURCE_URL, STATION_LOCATOR_URL, RANGE_SOURCE_URL],
            "notice": "31 station names transcribed from Yavatmal Police organisational structure and grouped by the six published SDPO subdivisions. Cyber Police Station and specialist branches are excluded from the 31 general station entries. The official locator has separate addresses; this directory does not invent phone contacts. Range website reports 31 stations while its Marathi text elsewhere says 30; discrepancy should be confirmed with the district office."}
