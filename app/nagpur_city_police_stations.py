"""Nagpur City Police public station directory from the official police website."""
SOURCE_URL = "https://nagpurpolice.gov.in/police-stations"

# Public station contact details transcribed from Nagpur City Police's own page.
# Specialist cyber police stations are retained but separately classified.
STATIONS = [
    ("Ajni", "2746555 / 2706361", "ajanipst.ngp@gmail.com", "police_station"),
    ("Ambazari", "0712-2560008", "ps.ambazari.ngp@mahapolice.gov.in", "police_station"),
    ("Bajaj Nagar", "0712-2560024", "bajajnagarps.ngp@gmail.com", "police_station"),
    ("Beltarodi", "0712-2560032", "ps.beltarodi.ngp-mh@gov.in", "police_station"),
    ("Bhandewadi", "9823222571", "psbhandewadinagpurcity@gmail.com", "police_station"),
    ("Dhantoli", "0712-2560014", "ps.dhantoli.ngp@mahapolice.gov.in", "police_station"),
    ("Ganeshpeth", "0712-2560009", "ps.ganeshpeth.ngp@mahapolice.gov.in", "police_station"),
    ("Gittikhadan", "0712-2560025", "ps.gittikhadan.ngp@mahapolice.gov.in", "police_station"),
    ("Hingna", "0712-2560013", "ps.hingna-ngp.r@mahapolice.gov.in", "police_station"),
    ("Hudkeshwar", "0712-2560027", "ps.hudkeshwar.ngp@mahapolice.gov.in", "police_station"),
    ("Imamwada", "0712-2560003", "ps.imamwada.ngp@mahapolice.gov.in", "police_station"),
    ("Jaripatka", "0712-2560028", "ps.jaripatka.ngp@mahapolice.gov.in", "police_station"),
    ("Kalamna", "0712-2560017", "ps.kalamna.ngp@mahapolice.gov.in", "police_station"),
    ("Kapil Nagar", "0712-2560023", "ps.kapilnagar.ngp-mh@gov.in", "police_station"),
    ("Khaparkheda", "9623703090", "ps.khaparkheda_ngp.r@mahapolice.gov.in", "police_station"),
    ("Koradi", "0712-2560033", "ps.koradi.ngp@mahapolice.gov.in", "police_station"),
    ("Kotwali", "0712-2560002", "kotwalips.ngp@gmail.com", "police_station"),
    ("Lakadganj", "0712-2560020", "ps.lakadganj.ngp@mahapolice.gov.in", "police_station"),
    ("Mankapur", "0712-2560030", "mankapurps.ngp@gmail.com", "police_station"),
    ("MIDC", "0712-2560007", "Ps.midc.nag@mahapolice.gov.in", "police_station"),
    ("Nandanvan", "0712-2560010", "ps.nandanvan.ngp@mahapolice.gov.in", "police_station"),
    ("New Kamptee", "0712-2560012", "kampteewireless@gmail.com", "police_station"),
    ("North Cyber Police Station", "0712-2584377", "ps.cybernagpur-mh@gov.in", "specialist_cyber_police_station"),
    ("Old Kamptee", "0712-2560005", "ps.junikamthi.ngp-mh@mah.gov.in", "police_station"),
    ("Panchpaoli", "0712-2560026", "panchpaoli.ngp@gmail.com", "police_station"),
    ("Pardi", "0712-2560006", "ps.pardi.ngp-mh@gov.in", "police_station"),
    ("R P Nagar", "0712-2560018", "ps.pratapnagar.ngp@mahapolice.gov.in", "police_station"),
    ("Sadar", "0712-2560019", "sadar.ngp@mahapolice.gov.in", "police_station"),
    ("Sakkardara", "0712-2560016", "sakkardaraps.ngp@gmail.com", "police_station"),
    ("Shanti Nagar", "0712-2560031", "ps.shantingr.ngpmh@gov.in", "police_station"),
    ("Sitabuldi", "0712-2560001", "ps.sitabuldi.ngp@mahapolice.gov.in", "police_station"),
    ("Sonegaon", "0712-2560029", "sonegaonps.ngp@gmail.com", "police_station"),
    ("South Cyber Police Station", "", "ps.cybernagpur-mh@gov.in", "specialist_cyber_police_station"),
    ("Tahsil", "0712-2560015", "Ps.tahsil.ngp@mahapolicegov.in", "police_station"),
    ("Wadi", "07104-220928", "ps.wadi.ngp@mahapolice.gov.in", "police_station"),
    ("Wathoda", "0712-2560004", "ps.wathoda.ngp@mahapolice.gov.in", "police_station"),
    ("Yashodhara Nagar", "0712-2560022", "ps.yashodhara.ngp@mahapolice.gov.in", "police_station"),
]

def search_nagpur_city_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {
            "name": name,
            "district": "Nagpur City",
            "phone": phone or None,
            "email": email or None,
            "record_type": kind,
            "source_url": SOURCE_URL,
            "contact_status": "published_on_official_nagpur_city_police_station_page",
        }
        for name, phone, email, kind in STATIONS
        if not q or q in f"{name} {phone} {email} Nagpur City".casefold()
    ]
    return {
        "district": "Nagpur City",
        "count": len(records),
        "published_station_entries": len(STATIONS),
        "general_police_stations": sum(1 for row in STATIONS if row[3] == "police_station"),
        "specialist_station_entries": sum(1 for row in STATIONS if row[3] != "police_station"),
        "records": records,
        "source_urls": [SOURCE_URL],
        "notice": (
            "Entries are transcribed from Nagpur City Police's official police-stations "
            "page. The two cyber police stations are retained as separately labelled "
            "specialist entries. Numbers and email addresses are displayed as published "
            "on the source page; verify before operational use. Directory snapshot only; "
            "no live FIR/CCTNS records are connected."
        ),
    }
