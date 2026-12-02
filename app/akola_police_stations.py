"""Akola Police public police-station directory."""
SOURCE_URL = "https://akolapolice.gov.in/en/about/contact"
DISTRICT_SOURCE_URL = "https://akola.gov.in/en/police-stations/"
RANGE_SOURCE_URL = "https://igpamravatirange.gov.in/districts.php?lang=mr"
STATIONS = [["City Kotwali","07242445320","9552534796","ps.citykotwali.akola@mahapolice.gov.in"],["Ramdaspeth","07242411324","8830536611","ps.ramdaspeth.akola@mahapolice.gov.in"],["Civil Line","07242445330","9823680782","ps.civilline.akola@mahapolice.gov.in"],["Old City","07242442244","7768839964","ps.oldcity.akola@mahapolice.gov.in"],["Akot File","07242470036","8411937110","ps.akotfile.akola@mahapolice.gov.in"],["Khadan","07242402332","9823723032","ps.khadan.akola@mahapolice.gov.in"],["Dabki Road","07242445340","","ps.dabkiroad.akola@mahapolice.gov.in"],["M.I.D.C.","07242258399","7774099359","ps.midc.akola@mahapolice.gov.in"],["Akot City","07258222642","8805987458","ps.akot.akola@mahapolice.gov.in"],["Akot Rural","07258224100","9850394342","ps.akotgramin.akola@mahapolice.gov.in"],["Dahihanda","07242222546","9604364406","ps.dahihanda.akola@mahapolice.gov.in"],["Telhara","07258231230","9175642421","ps.telhara.akola@mahapolice.gov.in"],["Hivarkhed","07258228223","8104976988","ps.hiwarkhed.akola@mahapolice.gov.in"],["Murtizapur City","07256243469","8668365878","ps.murtizapur.akola@mahapolice.gov.in"],["Murtizapur Rural","07256242020","9823769166","ps.mzrrural.akola@mahapolice.gov.in"],["Borgaon (Manju)","07242238126","9850258213","ps.borgaon.akola@mahapolice.gov.in"],["Barshitakli","07255252034","9420246968","ps.barshitakli.akola@mahapolice.gov.in"],["Pinjar","07255255054","9307042294","ps.pinjar.akola@mahapolice.gov.in"],["Mana","07256246032","7517552954","ps.mana.akola@mahapolice.gov.in"],["Balapur","07257232120","9657009727","ps.balapur.akola@mahapolice.gov.in"],["Patur","07254243228","9823939100","ps.patur.akola@mahapolice.gov.in"],["Channi","07254248011","9923416668","ps.channi.akola@mahapolice.gov.in"],["Ural","07257236012","7020240448","ps.ural.akola@mahapolice.gov.in"]]

def search_akola_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {"name": name, "phone": phone, "mobile": mobile, "email": email,
         "district": "Akola", "source_url": SOURCE_URL,
         "contact_status": "published_on_official_akola_police_directory"}
        for name, phone, mobile, email in STATIONS
        if not q or q in f"{name} {phone} {mobile} {email} Akola".casefold()
    ]
    return {
        "district": "Akola", "count": len(records),
        "published_station_count": len(STATIONS), "range_reported_station_count": 23,
        "records": records,
        "source_urls": [SOURCE_URL, DISTRICT_SOURCE_URL, RANGE_SOURCE_URL],
        "notice": "23 police-station entries transcribed from Akola Police official contact directory. The Amravati Range separately reports 23 police stations. Subdivision offices, senior officers, specialist units and helplines are excluded from the station count. Contacts are published directory snapshots, not live availability or FIR/CCTNS data."
    }
