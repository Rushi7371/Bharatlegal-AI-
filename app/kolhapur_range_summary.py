"""Official Kolhapur Range district station-count and SP office summary.

Counts are copied from the current official Kolhapur Range jurisdiction page.
This is administrative summary metadata, not an enumerated station directory.
"""
SOURCE_URL = "https://kolhapurrange.mahapolice.gov.in/en/about/jurisdiction-map"
CONTACTS_URL = "https://kolhapurrange.mahapolice.gov.in/en/important-contacts"
DISTRICTS = [
    {"district":"Kolhapur","police_station_count":31,"sdpo_count":6},
    {"district":"Sangli","police_station_count":25,"sdpo_count":6},
    {"district":"Satara","police_station_count":32,"sdpo_count":7},
    {"district":"Pune Rural","police_station_count":33,"sdpo_count":8},
    {"district":"Solapur Rural","police_station_count":25,"sdpo_count":7},
]
SP_OFFICES = [
    {"district":"Kolhapur","phone":"0231-2653960","email":"sp.kolhapur@mahapolice.gov.in"},
    {"district":"Sangli","phone":"0233-2672323","email":"sp.sangli@mahapolice.gov.in"},
    {"district":"Satara","phone":"02162-232225","email":"sp.satara@mahapolice.gov.in"},
    {"district":"Pune Rural","phone":"020-25655050","email":"sp.pune.r@mahapolice.gov.in"},
    {"district":"Solapur Rural","phone":"0217-2732001","email":"sp.solapur.r@mahapolice.gov.in"},
]
def get_kolhapur_range_summary(district: str = "") -> dict:
    q=district.strip().casefold()
    rows=[dict(row) for row in DISTRICTS if not q or q in row["district"].casefold()]
    offices=[dict(row) for row in SP_OFFICES if not q or q in row["district"].casefold()]
    return {
        "range":"Kolhapur Range",
        "districts":rows,
        "district_count":len(rows),
        "police_station_count":sum(row["police_station_count"] for row in rows),
        "sdpo_count":sum(row["sdpo_count"] for row in rows),
        "sp_offices":offices,
        "source_urls":[SOURCE_URL,CONTACTS_URL],
        "notice":"These are official range-level district counts, not a list of station names. Use the individual district directory endpoints for station-level records.",
    }
