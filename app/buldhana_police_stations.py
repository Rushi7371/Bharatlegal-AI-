"""Buldhana Police official station directory."""
SOURCE_URL = "https://buldhana.nic.in/en/policestations/"
ORG_SOURCE_URL = "https://buldhanapolice.gov.in/en/about/org-structure"
RANGE_SOURCE_URL = "https://igpamravatirange.gov.in/districts.php?lang=en"
STATIONS = [["Amdapur","07264-264034","ps.amdapur.buld@mahapolice.gov.in"],["Andhera","07261-265033","ps.andhera.buld@mahapolice.gov.in"],["Bibi","07260-271250","psbibi.buld@mahapolice.gov.in"],["Borakhedi","07267-245226","ps.borakhedi.buld@mahapolice.gov.in"],["Buldhana City","07262-241255","ps.buldhanacity.buld@mahapolice.gov.in"],["Buldhana Rural","07262-241255","ps.buldhanarural.buld@mahapolice.gov.in"],["Chikhali","07264-242067","ps.chikhali.buld@mahapolice.gov.in"],["Deulgaon Raja","07261-232002","ps.deulgaonraja.buld@mahapolice.gov.in"],["Dhad","07262-265132","psdhad.buld@mahapolice.gov.in"],["Dhamangaon Badhe","07267-241541","ps.dhamangaonbadhe.buld@mahapolice.gov.in"],["Dongaon","07268-266240","ps.dongaon.buld@mahapolice.gov.in"],["Hiwarkhed","07263-266636","ps.hiwarkhed.buld@mahapolice.gov.in"],["Jalamb","07265-277542","ps.jalamb.buld@mahapolice.gov.in"],["Jalgaon Jamod","07266-221530","ps.jalgaonjamod.buld@mahapolice.gov.in"],["Janephal","07268-262533","ps.janefal.buld@mahapolice.gov.in"],["Khamgaon City","07263-252038","ps.khamgaoncity.buld@mahapolice.gov.in"],["Khamgaon Rural","07263-252295","ps.khamgaonrural.buld@mahapolice.gov.in"],["Kingaon Raja","07269-264433","ps.kingaonraja.buld@mahapolice.gov.in"],["Lonar","07260-221321","ps.lonar.buld@mahapolice.gov.in"],["Malkapur City","07267-222018","ps.malkapurcity.buld@mahapolice.gov.in"],["Malkapur Rural","07267-222258","ps.malkapurrural.buld@mahapolice.gov.in"],["Mehkar","07268-224536","ps.mehkar.buld@mahapolice.gov.in"],["MIDC Malkapur","07267-262400","psmidc.buld@mahapolice.gov.in"],["Nandura","07265-221028","ps.nandura.buld@mahapolice.gov.in"],["Pimpalgaon Raja","07263-271234","ps.pimpalgaonraja.buld@mahapolice.gov.in"],["Raipur","07262-270030","ps.raipur.buld@mahapolice.gov.in"],["Sakharkherda","07264-266038","ps.sakharkherda.buld@mahapolice.gov.in"],["Shegaon City","07265-252010","ps.shegaoncity.buld@mahapolice.gov.in"],["Shegaon Rural","07265-253010","psshegaonrural.buld@mahapolice.gov.in"],["Shivaji Nagar","07263-252142","ps.shivajinagar.buld@mahapolice.gov.in"],["Sindkhed Raja","07269-234244","ps.sindkhedraja.buld@mahapolice.gov.in"],["Sonala","07266-238538","pssonala.buld@mahapolice.gov.in"],["Tamgaon","07266-232232","ps.tamgaon.buld@mahapolice.gov.in"]]

def search_buldhana_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {"name": name, "phone": phone, "email": email, "district": "Buldhana",
         "source_url": SOURCE_URL, "contact_status": "published_by_district_government"}
        for name, phone, email in STATIONS
        if not q or q in f"{name} {phone} {email} Buldhana".casefold()
    ]
    return {
        "district": "Buldhana", "count": len(records),
        "published_station_count": len(STATIONS), "range_reported_station_count": 33,
        "records": records, "source_urls": [SOURCE_URL, ORG_SOURCE_URL, RANGE_SOURCE_URL],
        "notice": "33 police stations transcribed from Buldhana District Government directory. Buldhana Police organisational chart and Amravati Range also list 33 stations. SDPO offices and specialist branches are excluded. Contact details are published snapshots; verify before operational use."
    }
