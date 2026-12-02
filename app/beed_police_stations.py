"""Beed police station directory transcribed from official district-government pages."""
SOURCE_URLS = [
    "https://beed.gov.in/en/public-utility-category/police-station/",
    "https://beed.gov.in/en/public-utility-category/police-station/page/2/",
]
STATIONS = [
    ("Aashti","02441-232533","ps.ashti.beed@mahapolice.gov.in","414203"),
    ("Amalner","02444-241533","ps.amalner.beed@mahapolice.gov.in","413207"),
    ("Ambajogai City","02446-247100","ps.ambajogaic.beed@mahapolice.gov.in","431517"),
    ("Ambajogai Gramin","02446-248542","ps.ambajogair.beed@mahapolice.gov.in","431517"),
    ("Ambhora","02441-241133","ps.ambhora.beed@mahapolice.gov.in","414202"),
    ("Bardapur","02446-271320","ps.bardapur.beed@mahapolice.gov.in","431517"),
    ("Beed City","02442-222334","ps.beedcity.beed@mahapolice.gov.in","431122"),
    ("Beed Gramin","02442-222422","ps.beedrural.beed@mahapolice.gov.in","431122"),
    ("Chaklamba","02447-258033","ps.chaklamba.beed@mahapolice.gov.in","431130"),
    ("Cyber Police Station","02442-227644","ps.cyber.beed@mahapolice.gov.in","431122"),
    ("Dharur","02445-244138","ps.dharur.beed@mahapolice.gov.in","431124"),
    ("Dindrud","02443-244533","ps.dindrud.beed@mahapolice.gov.in","431128"),
    ("Georai","02447-262100","ps.georai.beed@mahapolice.gov.in","431127"),
    ("Kaij","02445-252238","ps.kaij.beed@mahapolice.gov.in","431517"),
    ("Majalgaon City","02443-234120","ps.majalgaonc.beed@mahapolice.gov.in","431131"),
    ("Majalgaon Gramin","02443-234033","ps.majalgaonr.beed@mahapolice.gov.in","431131"),
    ("Neknoor","02442-250533","ps.neknoor.beed@mahapolice.gov.in","431125"),
    ("Parli City","02446-222036","ps.parlicity.beed@mahapolice.gov.in","431520"),
    ("Parli Gramin","02446-222236","ps.parlirural.beed@mahapolice.gov.in","431520"),
    ("Patoda","02444-242533","ps.patoda.beed@mahapolice.gov.in","414204"),
    ("Peth Beed","02442-223234","ps.pethbeed.beed@mahapolice.gov.in","431122"),
    ("Pimpalner","02442-254533","ps.pimpalner.beed@mahapolice.gov.in","431153"),
    ("Sambhajinagar","02446-223036","ps.sambhajinagar.beed@gmail.com","431122"),
    ("Shirur","02444-259539","ps.shirur.beed@mahapolice.gov.in","413249"),
    ("Shivajinagar","02442-233056","ps.shivajinagar.beed@mahapolice.gov.in","431122"),
    ("Sirsala","02446-262433","ps.sirsala.beed@mahapolice.gov.in","431128"),
    ("Talwada","02447-252013","ps.talwada.beed@mahapolice.gov.in","431127"),
    ("Wadwani","02443-257533","ps.wadwani.beed@mahapolice.gov.in","431144"),
    ("Yusuf Wadgaon","02445-232504","ps.ywadgaon.beed@mahapolice.gov.in","431517"),
]


def search_beed_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {"name":name,"phone":phone,"email":email,"pincode":pincode,
         "district":"Beed","organisation":"Beed Police",
         "source_url":SOURCE_URLS[0 if index < 20 else 1]}
        for index,(name,phone,email,pincode) in enumerate(STATIONS)
        if not q or q in " ".join((name,phone,email,pincode)).casefold()
    ]
    return {
        "district":"Beed",
        "count":len(records),
        "published_entries":len(STATIONS),
        "beed_police_locator_count":28,
        "source_urls":SOURCE_URLS,
        "records":records,
        "notice":"Directory snapshot transcribed from two Beed District Government pages. The official Beed Police station locator separately reports 28 stations, while the district-government pages list 29 entries; the difference is disclosed and not silently reconciled. Verify contacts and jurisdiction before operational use. Not a live station-status or FIR feed.",
        "coverage_note":"29 directory entries published by the district administration; the Beed Police website locator reports 28 stations.",
    }
