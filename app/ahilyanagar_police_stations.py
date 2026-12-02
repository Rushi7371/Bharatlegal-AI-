"""Police station directory published by Ahilyanagar District Administration."""
SOURCE_URL = "https://ahmednagar.nic.in/en/public-utility-category/ps/"
STATIONS = [
    {"name":"Ahilyanagar Taluka","address":"Taluka Ahilyanagar, District Ahilyanagar","phone":"0241-2416122","pincode":"414001"},
    {"name":"Akole","address":"Taluka Akole, District Ahilyanagar","phone":"02424-221333","pincode":"422601"},
    {"name":"Ashvi","address":"At Post Ashvi, Taluka Sangamner, District Ahilyanagar","phone":"02425-241161","pincode":"413714"},
    {"name":"Belwandi","address":"At Post Belwandi, Taluka Shrigonda, District Ahilyanagar","phone":"02487-250233","pincode":"413702"},
    {"name":"Bhingar Camp","address":"District Ahilyanagar","phone":"0241-2416121","pincode":"414002"},
    {"name":"Ghargaon","address":"At Post Ghargaon, Taluka Ghargaon, District Ahilyanagar","phone":"02425-270533","pincode":"413728"},
    {"name":"Jamkhed","address":"Taluka Jamkhed, District Ahilyanagar","phone":"02421-221033","pincode":"413201"},
    {"name":"Karjat","address":"Taluka Karjat, District Ahilyanagar","phone":"02489-222333","pincode":"414402"},
    {"name":"Kopargaon City","address":"Taluka Kopargaon, District Ahilyanagar","phone":"02423-222333","pincode":"423601"},
    {"name":"Kotwali","address":"District Ahilyanagar","phone":"0241-2416117","pincode":"414001"},
]


def search_ahilyanagar_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    matches = [
        {**row, "district":"Ahilyanagar", "organisation":"Ahilyanagar Police",
         "source_url":SOURCE_URL}
        for row in STATIONS
        if not q or q in " ".join(str(v) for v in row.values()).casefold()
    ]
    return {
        "district":"Ahilyanagar",
        "count":len(matches),
        "published_entries":len(STATIONS),
        "source_url":SOURCE_URL,
        "records":matches,
        "notice":"Directory snapshot published by Ahilyanagar District Administration; page last updated 29 October 2026. This is the 10 entries currently published on that page, not a claim of complete district station coverage or live station status. Verify contacts before operational use.",
    }
