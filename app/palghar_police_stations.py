"""Palghar Police jurisdiction map directory with station contacts."""
SOURCE_URL = "https://palgharpolice.gov.in/en/about/jurisdiction-map"
ROWS = [
("Boisar","Boisar","8669604044","pi.boisar.plgr@mahapolice.gov.in","police_station"),
("Cyber","Palghar","8806704075","cybercell.plgr@mahapolice.gov.in","cyber_police_station"),
("Dahanu","Dahanu","8669604052","dahanu.tr@mahapolice.gov.in","police_station"),
("Gholwad","Dahanu","8669604054","pi.gholwad.plgr@mahapolice.gov.in","police_station"),
("Jawhar","Jawhar","8669604060","pi.jawhar.plgr@mahapolice.gov.in","police_station"),
("Kasa","Palghar","8669604066","pi.kasa.plgr@mahapolice.gov.in","police_station"),
("Kelva","Palghar","8624047600","pi.kelwa.plgr@mahapolice.gov.in","police_station"),
("Manor","Palghar","8669604035","pi.manor.plgr@mahapolice.gov.in","police_station"),
("Mokhada","Jawhar","8669604068","pi.mokhada.plgr@mahapolice.gov.in","police_station"),
("Palghar","Palghar","8669604033","pi.palghar.plgr@mahapolice.gov.in","police_station"),
("Saphale","Palghar","9923962304","pi.saphala.plgr@mahapolice.gov.in","police_station"),
("Satpati","Palghar","8669604040","pi.satpati.plgr@mahapolice.gov.in","police_station"),
("Talasari","Dahanu","8669604056","pi.talasari.plgr@mahapolice.gov.in","police_station"),
("Tarapur","Boisar","8669604046","pi.tarapur.plgr@mahapolice.gov.in","police_station"),
("Vangaon","Boisar","8669604047","pi.vangaon.plgr@mahapolice.gov.in","police_station"),
("Vikramgad","Jawhar","8669604062","vikramgad.tr@mahapolice.gov.in","police_station"),
("Wada","Jawhar","8669604064","pi.wada.plgr@mahapolice.gov.in","police_station"),
]
def search_palghar_police_stations(query: str = "") -> dict:
    q=query.strip().casefold()
    records=[{"name":n,"district":"Palghar","subdivision":sd,"record_type":kind,
              "phone":p,"email":e,"source_url":SOURCE_URL,
              "verification_status":"palghar_police_jurisdiction_directory"}
             for n,sd,p,e,kind in ROWS if not q or q in " ".join((n,sd,kind)).casefold()]
    return {"district":"Palghar","count":len(records),"records":records,
            "source_urls":[SOURCE_URL],
            "notice":"Palghar Police jurisdiction page lists 17 entries: 16 police stations and one separately classified cyber police station. This snapshot follows that page."}
