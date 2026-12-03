"""Official Chhatrapati Sambhajinagar Rural police station directory snapshot.
Transcribed from the Chhatrapati Sambhajinagar Range district selector page.
The range page currently displays seven entries under this Rural unit.
"""
SOURCE_URL = "https://igcsn.mahapolice.gov.in/units.php?d=sambhajinagar-rural"
STATIONS = [
 ("Chhatrapati Sambhajinagar Rural Police Station","Chhatrapati Sambhajinagar","0240-2380808"),
 ("Gangapur Police Station","Gangapur","0240-2554111"),
 ("Kannad Police Station","Kannad","02435-220100"),
 ("Phulambri Police Station","Phulambri","0240-2622333"),
 ("Paithan Police Station","Paithan","02431-223100"),
 ("Sillod Police Station","Sillod","02437-222100"),
 ("Vaijapur Police Station","Vaijapur","02436-222100"),
]
def search_chhatrapati_sambhajinagar_rural_stations(query: str = "") -> dict:
 q=query.strip().casefold()
 records=[{"name":name,"district":"Chhatrapati Sambhajinagar Rural",
           "taluka":taluka,"record_type":"police_station","phone":phone,
           "source_url":SOURCE_URL,
           "verification_status":"official_range_police_station_directory"}
          for name,taluka,phone in STATIONS if not q or q in name.casefold() or q in taluka.casefold()]
 return {"district":"Chhatrapati Sambhajinagar Rural","count":len(records),
         "records":records,"source_urls":[SOURCE_URL],
         "official_listed_entry_count":7,
         "notice":"Seven entries are displayed under Chhatrapati Sambhajinagar Rural on the official Range police-station page. This count describes the page snapshot, not a separate claim that the district has exactly seven operational police stations."}
