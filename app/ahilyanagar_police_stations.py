"""Police station directory published by Ahilyanagar District Administration.

Only actual police-station entries are included; SDPO subdivision offices shown
in the same paginated category are deliberately excluded.
"""
SOURCE_URLS = [
    "https://ahmednagar.nic.in/en/public-utility-category/ps/",
    "https://ahmednagar.nic.in/en/public-utility-category/ps/page/2/",
    "https://ahmednagar.nic.in/en/public-utility-category/ps/page/3/",
    "https://ahmednagar.nic.in/en/public-utility-category/ps/page/4/",
]
STATIONS = [
    ("Ahilyanagar Taluka","Taluka Ahilyanagar, District Ahilyanagar","0241-2416122","414001"),
    ("Akole","Taluka Akole, District Ahilyanagar","02424-221333","422601"),
    ("Ashvi","At Post Ashvi, Taluka Sangamner, District Ahilyanagar","02425-241161","413714"),
    ("Belwandi","At Post Belwandi, Taluka Shrigonda, District Ahilyanagar","02487-250233","413702"),
    ("Bhingar Camp","District Ahilyanagar","0241-2416121","414002"),
    ("Ghargaon","At Post Ghargaon, Taluka Ghargaon, District Ahilyanagar","02425-270533","413728"),
    ("Jamkhed","Taluka Jamkhed, District Ahilyanagar","02421-221033","413201"),
    ("Karjat","Taluka Karjat, District Ahilyanagar","02489-222333","414402"),
    ("Kopargaon City","Taluka Kopargaon, District Ahilyanagar","02423-222333","423601"),
    ("Kotwali","District Ahilyanagar","0241-2416117","414001"),
    ("Loni","At Post Loni, Taluka Rahata, District Ahilyanagar","02422-273433","413736"),
    ("MIDC","M.I.D.C., Taluka Nagar, District Ahilyanagar","0241-2416123","414001"),
    ("Newasa","Taluka Newasa, District Ahilyanagar","02427-211233","414603"),
    ("Parner","Taluka Parner, District Ahilyanagar","02488-221533","414302"),
    ("Pathardi","Taluka Pathardi, District Ahilyanagar","02428-222333","414102"),
    ("Rahata","Taluka Rahata, District Ahilyanagar","02423-242233","423107"),
    ("Rahuri","Taluka Rahuri, District Ahilyanagar","02426-232433","413705"),
    ("Rajur","At Post Rajur, Taluka Akole, District Ahilyanagar","02424-251033","422604"),
    ("Sangamner City","Sangamner City, Taluka Sangamner, District Ahilyanagar","02425-220819","422605"),
    ("Sangamner Taluka","Taluka Sangamner, District Ahilyanagar","02425-225433","422605"),
    ("Shani Shingnapur","At Post Shani Shingnapur, Taluka Newasa, District Ahilyanagar","","414105"),
    ("Shevgaon","Taluka Shevgaon, District Ahilyanagar","02429-221233","414502"),
    ("Shirdi","At Post Shirdi, Taluka Rahata, District Ahilyanagar","02423-255133","423109"),
    ("Shrigonda","Taluka Shrigonda, District Ahilyanagar","02487-222333","413701"),
    ("Shrirampur City","City Police Station, Taluka Shrirampur, District Ahilyanagar","02422-222666","413709"),
    ("Shrirampur Taluka","Taluka Shrirampur, District Ahilyanagar","02422-222333","413709"),
    ("Sonai","At Post Sonai, Taluka Newasa, District Ahilyanagar","02427-231533","414105"),
    ("Supa","At Post Supa, Taluka Parner, District Ahilyanagar","02488-243233","414301"),
    ("Tofkhana","District Ahilyanagar","0241-2416118","414001"),
]


def search_ahilyanagar_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    matches = [
        {"name":name,"address":address,"phone":phone,"pincode":pincode,
         "district":"Ahilyanagar","organisation":"Ahilyanagar Police",
         "source_url":SOURCE_URLS}
        for name,address,phone,pincode in STATIONS
        if not q or q in " ".join((name,address,phone,pincode)).casefold()
    ]
    return {
        "district":"Ahilyanagar",
        "count":len(matches),
        "published_entries":len(STATIONS),
        "source_urls":SOURCE_URLS,
        "records":matches,
        "notice":"Directory snapshot from four pages published by Ahilyanagar District Administration, last updated 29 October 2026 (pages 1–3) and 25 August 2026 (page 4). Includes police stations only and excludes SDPO offices. Verify contacts before operational use; not a live station-status or FIR feed.",
    }
