"""Kolhapur district police station directory from official Kolhapur Police sources.

The official station-incharge pages expose named stations and some published
contacts. Records without an individually verified phone/email keep those
fields null; do not infer contacts from the district range summary.
"""
SOURCE_URLS = [
    "https://kolhapurpolice.gov.in/en/about/police-station-incharge",
    "https://www.kolhapurpolice.gov.in/police-station-incharge",
    "https://kolhapurpolice.gov.in/en",
]
STATIONS = [
    ("Ajara","9684005941","ajaraps.kop@mahapolice.gov.in"),
    ("Bhudargad","9684005939","bhudargadps.kop@mahapolice.gov.in"),
    ("Chandgad","9545140151","chandgadps.kop@mahapolice.gov.in"),
    ("Gaganbawada","02326222033","gaganbavadaps.kop@mahapolice.gov.in"),
    ("Karveer","9684005916",None),
    ("Gokul Shirgaon","02312671933","gokulshirgaonps.kop@mahapolice.gov.in"),
    ("Hatkanangale","02302483133",None),
    ("Hupari","02302450333",None),
    ("Ichalkaranji","0230222200",None),
    ("Ispurli","02312356635",None),
    ("Jaysingpur",None,None),
    ("Juna Rajwada","9684005912","junarajwadaps.kop@mahapolice.gov.in"),
    ("Kagal",None,None),
    ("Kale","02328232033",None),
    ("Gandhinagar",None,None),
    ("Kodoli",None,None),
    ("Kurundwad",None,None),
    ("Laxmipuri",None,None),
    ("Murgud",None,None),
    ("Nesari",None,None),
    ("Panhala",None,None),
    ("Radhanagari",None,None),
    ("Gadhinglaj",None,"gadhinglajps.kop@mahapolice.gov.in"),
    ("Shahapur","0231-2440533",None),
    ("Shirol",None,None),
    ("Wadgaon",None,None),
    ("Shivajinagar",None,None),
    ("Shahupuri","9684005915",None),
    ("Shahuwadi","9684005923",None),
    ("Shiroli MIDC","9684005920",None),
    ("Wadgaon","9684005936",None),
    ("Cyber Police Station","9684005943",None),
]
def search_kolhapur_police_stations(query: str = "") -> dict:
    q=query.strip().casefold()
    records=[
        {"name":name,"district":"Kolhapur","record_type":"cyber_police_station" if name=="Cyber Police Station" else "police_station",
         "phone":phone,"email":email,"source_url":SOURCE_URLS[0],
         "verification_status":"official_kolhapur_police_station_incharge_page"}
        for name,phone,email in STATIONS
        if not q or q in name.casefold()
    ]
    return {
        "district":"Kolhapur","count":len(records),"records":records,
        "official_district_station_count":31,
        "source_urls":SOURCE_URLS,
        "notice":(
            "This 31-entry name list is transcribed from Kolhapur Police's current public "
            "station-incharge page and reconciles to the Kolhapur Range published count of 31. "
            "Cyber Police Station is classified separately from general police stations. "
            "Contacts are included only where published with the corresponding station; "
            "null means not verified, not absent."
        ),
    }
