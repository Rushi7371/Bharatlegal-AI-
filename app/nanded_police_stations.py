"""Nanded Police PI Officers public directory, transcribed from official site."""
SOURCE_URL = "https://nandedpolice.gov.in/pi_officers.php"
STATIONS = [["Vazirabad","9921004511","ps.vazirabad.nnd@mahapolice.gov.in"],["Shivajinagar","9922456222","ps.shivajinagar.nnd@mahapolice.gov.in"],["Bhagyanagar","9850188100","ps.bhagynagar.nnd@mahapolice.gov.in"],["Vimantal","9112251100","ps.vimantal.nnd@mahapolice.gov.in"],["Itwara","8552817101","ps.itwara.nnd@mahapolice.gov.in"],["Nanded Gramin","7798834263","ps.nandedrural.nnd@mahapolice.gov.in"],["Sonkhed","8999311947","ps.sonkhed.nnd@mahapolice.gov.in"],["Kandhar","9923798606","ps.kandhar.nnd@mahapolice.gov.in"],["Malakoli","9890916307","ps.malakoli.nnd@mahapolice.gov.in"],["Loha","9823263100","ps.loha.nnd@mahapolice.gov.in"],["Usmannagar","7972558735","ps.usmannagar.nnd@mahapolice.gov.in"],["Deglur","8080885533","ps.deglur.nnd@mahapolice.gov.in"],["Mukhed","8668583366","ps.mukhed.nnd@mahapolice.gov.in"],["Mukramabad","9082426369","ps.mukramabad.nnd@mahapolice.gov.in"],["Markhel","8888867757","ps.markhel.nnd@mahapolice.gov.in"],["Biloli","8329775627","ps.biloli.nnd@mahapolice.gov.in"],["Ramtirth","7588430805","ps.ramtirth.nnd@mahapolice.gov.in"],["Kuntur","9960157059","ps.kunttur.nnd@mahapolice.gov.in"],["Naigaon","8390391885","ps.naigaon.nnd@mahapolice.gov.in"],["Bhokar","9822281031","ps.bhokar.nnd@mahapolice.gov.in"],["Hadgaon","8693828777","ps.hadgaon.nnd@mahapolice.gov.in"],["Mantha","9764087449","ps.mantha.nnd@mahapolice.gov.in"],["Tamsa","9309160838","ps.tamsa.nnd@mahapolice.gov.in"],["Himayatnagar","9518366397","ps.himayatnagar.nnd@mahapolice.gov.in"],["Ardhapur","9821869685","ps.ardhapur.nnd@mahapolice.gov.in"],["Limbgaon","9404663861","ps.limbgaon.nnd@mahapolice.gov.in"],["Mudkhed","8888813649","ps.mudkhed.nnd@mahapolice.gov.in"],["Barad","8237703777","ps.barad.nnd@mahapolice.gov.in"],["Dharmabad","9923416949","ps.dharmabad.nnd@mahapolice.gov.in"],["Umri","8425995454","ps.umri.nnd@mahapolice.gov.in"],["Kondalwadi","9096955912","ps.kondalwadi.nnd@mahapolice.gov.in"],["Kinwat","9518773302","ps.kinwat.nnd@mahapolice.gov.in"],["Islapur","9923794742","ps.islapur.nnd@mahapolice.gov.in"],["Mahur","9823162824","ps.mahur.nnd@mahapolice.gov.in"],["Sindkhed","9175324824","ps.sindkhed.nnd@mahapolice.gov.in"],["Mandvi","8767493202","ps.mandvi.nnd@mahapolice.gov.in"]]

def search_nanded_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {"name": name, "published_contact": phone, "email": email,
         "district": "Nanded", "source_url": SOURCE_URL,
         "contact_status": "published_on_official_police_inspector_officers_page"}
        for name, phone, email in STATIONS
        if not q or q in f"{name} {phone} {email} Nanded".casefold()
    ]
    return {
        "district": "Nanded", "count": len(records),
        "published_directory_entries": len(STATIONS), "records": records,
        "source_urls": [SOURCE_URL],
        "notice": "36 Police Inspector/Assistant Police Inspector station entries transcribed from the official Nanded Police PI Officers page. Publicly displayed contacts are a directory snapshot, not live officer availability or FIR/CCTNS data. Verify before operational use."
    }
