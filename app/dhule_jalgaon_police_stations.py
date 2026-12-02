"""Official district-government police station directory snapshots for Dhule and Jalgaon."""
DHULE_SOURCE = "https://dhule.gov.in/en/police-station/"
JALGAON_SOURCE = "https://jalgaon.gov.in/en/police/"

DHULE = [
("Dhule City","02562-2888215"),("Aazadnagar","02562-288217"),("Chalisgaon Road","02562-231377"),
("Mohadi Upnagar","02562-288221"),("Deopur Police Station","02562-288219"),("West Deopur","02562-277299"),
("Dhule Taluka","02562-288222"),("Songir","02562-235223"),("Sakri","02568-242333"),
("Pimplner","02561-223033"),("Nijampur","02568-276233"),("Shindkheda","02566-222233"),
("Nardana","02566-277235"),("Dondaicha","02566-244023"),("Shirpur Taluka",""),
("Shirpur City","02563-255022"),("Thalner","02563-285233"),
]

JALGAON = [
("Dharangaon","02588-251333","ps.dharangaon.jal@mahapolice.gov.in"),
("Chopda Rural","02586-222101","ps.chopdarural.jal@mahapolice.gov.in"),
("Adawad","02586-232233","ps.adawad.jal@mahapolice.gov.in"),
("Chopda City","02586-220333","ps.chopdacity.jal@mahapolice.gov.in"),
("Marwad","02587-244233","ps.marwad.jal@mahapolice.gov.in"),
("Erandol","02588-244333","ps.erandol.jal@mahapolice.gov.in"),
("Parola","02587-222333","ps.parola.jal@mahapolice.gov.in"),
("Amalner","02587-223333","ps.amalner.jal@mahapolice.gov.in"),
("Pimpalgaon Hareshwar","02596-278255","ps.pimpalgaon.jal@mahapolice.gov.in"),
("Pahur","02580-242333","ps.pahur.jal@mahapolice.gov.in"),
("Jamner","02580-230033","ps.jamner.jal@mahapolice.gov.in"),
("Pachora","02596-240133","ps.pachora.jal@mahapolice.gov.in"),
("Bhadgaon","02596-213333","ps.bhadgaon.jal@mahapolice.gov.in"),
("Kasoda","02588-230333","ps.kasoda.jal@mahapolice.gov.in"),
("Mehunbare","02589-244023","ps.mehunbare.jal@mahapolice.gov.in"),
("Chalisgaon City","02589-222077","ps.chalisgaon.jal@mahapolice.gov.in"),
("Chalisgaon Rural","02589-225033","ps.chalisgaonrl.jal@mahapolice.gov.in"),
("Varangaon","02582-262333","ps.varangaon.jal@mahapolice.gov.in"),
("Savda","02584-222043","ps.savda.jal@mahapolice.gov.in"),
("Bodwad","02582-275333","ps.bodwad.jal@mahapolice.gov.in"),
("Muktainagar","02583-234333","ps.muktainagar.jal@mahapolice.gov.in"),
("Nimbhora","02585-280361","ps.nimbhora.jal@mahapolice.gov.in"),
("Raver","02585-250333","ps.raver.jal@mahapolice.gov.in"),
("Yawal","02585-261333","ps.yawal.jal@mahapolice.gov.in"),
("Faizpur","02585-245234","ps.faizpur.jal@mahapolice.gov.in"),
("Nashirabad","0257-2356333","ps.nashirabad.jal@mahapolice.gov.in"),
("Bhusawal Taluka","02582-222899","ps.bsltaluka.jal@mahapolice.gov.in"),
("Bhusawal Bazarpeth","02582-222399","ps.bslpeth.jal@mahapolice.gov.in"),
("Bhusawal City","02582-222200","ps.bslcity.jal@mahapolice.gov.in"),
("MIDC Jalgaon","02582-222200","ps.midc.jal@mahapolice.gov.in"),
("Shanipeth","0257-2225343","ps.shanipeth.jal@mahapolice.gov.in"),
("Jalgaon City","0257-2229693","ps.jalcity.jal@mahapolice.gov.in"),
("Ramanand Nagar","0257-2282864",""),
("Jalgaon Taluka","0257-2253002","ps.jaltaluka.jal@mahapolice.gov.in"),
("Jilhapeth","0257-2229733","ps.jilhapeth.jal@mahapolice.gov.in"),
("Fattepur","02580-242333","ps.fattepur.jal@mahapolice.gov.in"),
]


def search_dhule_jalgaon_police_stations(query: str = "", district: str = "") -> dict:
    records = []
    for name, phone in DHULE:
        records.append({"district":"Dhule","organisation":"Dhule Police","name":name,
                        "phone":phone,"email":"","source_url":DHULE_SOURCE})
    for name, phone, email in JALGAON:
        records.append({"district":"Jalgaon","organisation":"Jalgaon Rural Police","name":name,
                        "phone":phone,"email":email,"source_url":JALGAON_SOURCE})
    q, d = query.strip().casefold(), district.strip().casefold()
    matches = [dict(row) for row in records
               if (not q or q in " ".join(str(v) for v in row.values()).casefold())
               and (not d or d in row["district"].casefold())]
    return {
        "count":len(matches), "dhule_count":len(DHULE), "jalgaon_count":len(JALGAON),
        "source_urls":[DHULE_SOURCE,JALGAON_SOURCE], "records":matches,
        "notice":"District-government published directory snapshot. Verify contact details and jurisdiction before operational use. A blank field means the source did not publish that detail. Not a live FIR feed.",
    }
