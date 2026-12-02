"""Jalna police station directory from the official Jalna Police selector and station-in-charge list."""
SOURCE_URL = "https://jalnapolice.gov.in/"
CONTACT_SOURCE = "https://jalnapolice.gov.in/impcon.html"

# Station names follow the official selector. Contacts are copied only where
# the official station-in-charge list publishes them. The selector includes
# 19 entries while the district administration overview reports 16 stations
# and 8 chowkis; this dataset preserves that source discrepancy.
STATIONS = [
    ("Ambad", "9657478003", "02483-280416", "psambad.jalna@mahapolice.gov.in"),
    ("Ashti", "9404663234", "02484-225333", "psashti.jalna@mhahapolice.gov.in"),
    ("Badnapur", "9823721305", "02482-231033", "psbadnapur.jalna@mhahapolice.gov.in"),
    ("Bhokardan", "9370800100", "8459610497", "psbbhokardan.jalna@mhahapolice.gov.in"),
    ("Chandanzira", "7559476389", "02482-220100", "pscanhanzira.jalna@mhahapolice.gov.in"),
    ("Ghansawangi", "8600386644", "02483-278633", "psghansawangi.jalna@mhahapolice.gov.in"),
    ("Gondi", "9823382734", "02483-232033", "psgondi.jalna@mhahapolice.gov.in"),
    ("Hasnabad", "9766825409", "02482-2241233", "pshasnabad.jalna@mhahapolice.gov.in"),
    ("Jafrabad", "9850352033", "02485-222213", "psjaffrabad.jalna@mhahapolice.gov.in"),
    ("Kadim Jalna", "8975023100", "02482-220852", "pskadim.jalna@mhahapolice.gov.in"),
    ("Moujpuri", "9867796681", "", "psmoujpuri.jalna@mhahapolice.gov.in"),
    ("Mantha", "8779976767", "02484-220033", "psmantha.jalna@mhahapolice.gov.in"),
    ("Paradh", "7020920324", "02485-2249233", "psparadh.jalna@mahapolice.gov.in"),
    ("Partur", "8552003000", "02482-221033", "pspartur.jalna@mhahapolice.gov.in"),
    ("Sadar Bazar", "7770034777", "02482-23400", "passadarbazar.jalna@mhahapolice.gov.in"),
    ("Sevli", "8275042143", "02481-253233", "pssevli.jalna@mhahapolice.gov.in"),
    ("Tembhurni", "9867797131", "02485-226103", "pstembhurni.jalna@mhahapolice.gov.in"),
    ("Taluka Jalna", "7798641505", "02482-225650", "pstaluka.jalna@mhahapolice.gov.in"),
    ("Tirthpuri", "9975585050", "02482-220852", "pstirthpuri.jalna@mhahapolice.gov.in"),
]

def search_jalna_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {
            "name": name,
            "mobile": mobile,
            "phone": phone,
            "email": email,
            "district": "Jalna",
            "organisation": "Jalna Police",
            "source_url": SOURCE_URL,
            "contact_source_url": CONTACT_SOURCE,
            "contact_status": "published_on_official_police_station_incharge_list",
        }
        for name, mobile, phone, email in STATIONS
        if not q or q in f"{name} {mobile} {phone} {email} Jalna".casefold()
    ]
    return {
        "district": "Jalna",
        "count": len(records),
        "published_selector_entries": len(STATIONS),
        "records": records,
        "source_urls": [SOURCE_URL, CONTACT_SOURCE],
        "notice": "Names follow the official Jalna Police station selector (19 entries). Published contacts are transcribed from the official station-in-charge list. Jalna District Government separately reports 16 police stations and 8 chowkis; this app preserves the discrepancy and does not claim all 19 selector entries are confirmed distinct police stations. Contact details are a directory snapshot, not live officer availability or FIR data.",
    }
