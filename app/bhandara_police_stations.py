"""Bhandara District Police public station directory snapshot."""
SOURCE_URL = "https://www.bhandarapolice.gov.in/stations.php?lang=en"
CONTACT_SOURCE_URL = "https://www.bhandarapolice.gov.in/contact.php?lang=en"

# Station names, public contact numbers and addresses are transcribed from
# Bhandara District Police's own Police Stations page. The Cyber Police Station
# is retained as a separate specialist station entry, not merged into a general PS.
STATIONS = [
    ("Cyber Police Station Bhandara", "9823011177", "Behind Collector office, Police mukhyalaya, Bhandara", "specialist_cyber_police_station"),
    ("Adyal", "9518781763", "Pauni Road, Adyal 441903", "police_station"),
    ("Andhalgaon", "9923631019", "Bajar Chowk, Andhalgaon 441914", "police_station"),
    ("Dighori", "8806223322", "Lakhanur Road, Dighori 440024", "police_station"),
    ("Gobarwahi", "8805010062", "Tumsar Road, Gobarwahi 441907", "police_station"),
    ("Jawaharnagar", "8097098070", "Near Ordnance Factory, Jawaharnagar 441906", "police_station"),
    ("Kardi", "9923319575", "Kardi, Taluka Bhandara", "police_station"),
    ("Mohadi", "8888173756", "Tumsar Road, Mohadi 441909", "police_station"),
    ("Palandur", "9823403526", "Maregaon Road, Palandur 441809", "police_station"),
    ("Sihora", "8888893175", "Balaghat Road, Sihora 441915", "police_station"),
    ("Warthi", "9082827518", "Tumsar Road, Warthi 441905", "police_station"),
    ("Bhandara", "9823791692", "Gandhi Chowk, Bhandara 441904", "police_station"),
    ("Kardha", "9822299022", "Opposite Officer Club, National Highway No. 6, Bhandara 441906", "police_station"),
    ("Tumsar", "8975769495", "Main Road, Tumsar 441912", "police_station"),
    ("Pauni", "9422616542", "Pauni, Bhandara 441910", "police_station"),
    ("Lakhani", "8888887327", "Lakhni, Bhandara 441921", "police_station"),
    ("Sakoli", "8380075534", "Sakoli, Bhandara 441802", "police_station"),
    ("Lakhandur", "9822750087", "Lakhandur, Bhandara 441803", "police_station"),
]

def search_bhandara_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {
            "name": name,
            "district": "Bhandara",
            "phone": phone,
            "address": address,
            "record_type": kind,
            "source_url": SOURCE_URL,
            "contact_status": "number_published_on_official_station_listing",
        }
        for name, phone, address, kind in STATIONS
        if not q or q in f"{name} {phone} {address} Bhandara".casefold()
    ]
    return {
        "district": "Bhandara",
        "count": len(records),
        "published_station_entries": len(STATIONS),
        "general_police_stations": sum(1 for row in STATIONS if row[3] == "police_station"),
        "specialist_station_entries": sum(1 for row in STATIONS if row[3] != "police_station"),
        "records": records,
        "source_urls": [SOURCE_URL, CONTACT_SOURCE_URL],
        "notice": (
            "The Bhandara District Police website lists 18 station entries, including "
            "Cyber Police Station Bhandara. The listed phone numbers are published beside "
            "the station-in-charge entries on the official station page; they are shown as "
            "publicly published station contact numbers, not independently verified fixed "
            "landlines. Verify before operational use. Directory snapshot only; no live "
            "FIR/CCTNS records are connected."
        ),
    }
