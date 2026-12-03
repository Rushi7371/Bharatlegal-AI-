"""Chhatrapati Sambhajinagar City and Rural police unit source metadata.

Do not infer station names from dynamic website selectors. The city site exposes
a station selector but its option payload was not available in inspected text.
The inspected Range page snapshot exposes seven named rural entries; this is not a full station census.
"""
CITY = {
 "unit":"Chhatrapati Sambhajinagar City",
 "unit_type":"police_commissionerate",
 "official_website":"https://csncity.mahapolice.gov.in/en",
 "station_directory_page":"https://csncity.mahapolice.gov.in/en",
 "station_names_extracted":True,
 "station_names_count":None,
 "control_room":"0240-2240500",
 "control_room_mobile":"9226514013",
 "traffic_helpline":"8454999999",
 "women_helpline":"1091",
 "child_helpline":"1098",
 "elder_helpline":"1090",
 "cybercrime_helpline":"1930",
 "cybercrime_contact":"0240-2326514",
 "live_fir_api_confirmed":False,
 "notice":"Official City Police homepage exposes a station selector and citizen services, but the station selector's individual options were not available in inspected page text. No station names are fabricated."
}
RURAL = {
 "unit":"Chhatrapati Sambhajinagar Rural",
 "unit_type":"district_police",
 "official_website":"https://aurangabadruralpolice.gov.in/",
 "range_page":"https://igcsn.mahapolice.gov.in/about.php",
 "sp_office_phone":"0240-2380808",
 "sp_office_email":"sp.aurangabad.r@mahapolice.gov.in",
 "range_total_stations_all_four_districts":84,
 "station_entries_currently_listed_on_range_site":7,
 "station_names_extracted":False,
 "live_fir_api_confirmed":False,
 "notice":"The official Range district page currently displays seven named entries under Chhatrapati Sambhajinagar Rural. This is a page snapshot, not a claim that the district has exactly seven operational stations."
}
def get_chhatrapati_sambhajinagar_police_units():
 return {"city":dict(CITY),"rural":dict(RURAL),
         "sources":[CITY["official_website"],RURAL["official_website"],RURAL["range_page"]]}
