from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from fastapi.responses import FileResponse, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path
import os, io, json, base64, tempfile, threading, urllib.request, urllib.error
from app.maharashtra_sources import load_catalogue, check_source
from app.msme_compliance import build_issue_map as build_msme_issue_map, SOURCES as MSME_COMPLIANCE_SOURCES
from app.maharashtra_police_coverage import maharashtra_police_coverage
from app.newsroom import router as newsroom_router
from app.bhashini import router as bhashini_router
from app.matter_sharing import router as matter_sharing_router, ensure_schema as _matter_share_schema, access as _matter_access
from app.police_data import public_police_catalogue
from app.maharashtra_police_units import list_maharashtra_police_units
from app.thane_police_stations import search_thane_police_stations
from app.pune_rural_stations import search_pune_rural_stations
from app.pune_city_police_contacts import pune_city_police_contacts
from app.pune_city_smartcity_station_references import search_pune_city_smartcity_station_references
from app.solapur_city_station_references import search_solapur_city_station_references
from app.nashik_police_stations import search_nashik_police_stations
from app.dhule_jalgaon_police_stations import search_dhule_jalgaon_police_stations
from app.ahilyanagar_police_stations import search_ahilyanagar_police_stations
from app.beed_police_stations import search_beed_police_stations
from app.latur_police_stations import search_latur_police_stations
from app.dharashiv_police_stations import search_dharashiv_police_stations
from app.parbhani_police_stations import search_parbhani_police_stations
from app.yavatmal_police_stations import search_yavatmal_police_stations
from app.hingoli_fir_station_index import search_hingoli_fir_station_index
from app.buldhana_police_stations import search_buldhana_police_stations
from app.amravati_city_police_stations import search_amravati_city_police_stations
from app.amravati_rural_police_stations import search_amravati_rural_police_stations
from app.akola_police_stations import search_akola_police_stations
from app.washim_police_stations import search_washim_police_stations
from app.nanded_police_stations import search_nanded_police_stations
from app.jalna_police_stations import search_jalna_police_stations
from app.nandurbar_police_stations import search_nandurbar_police_stations
from app.gondia_police_stations import search_gondia_police_stations
from app.chandrapur_police_stations import search_chandrapur_police_stations
from app.wardha_police_stations import search_wardha_police_stations
from app.nagpur_rural_police_stations import search_nagpur_rural_police_stations
from app.nagpur_city_police_stations import search_nagpur_city_police_stations
from app.bhandara_police_stations import search_bhandara_police_stations
from app.gadchiroli_police_directory import search_gadchiroli_police_directory
from app.ratnagiri_police_stations import search_ratnagiri_police_stations
from app.raigad_police_stations import search_raigad_police_stations
from app.sindhudurg_police_stations import search_sindhudurg_police_stations
from app.palghar_police_stations import search_palghar_police_stations
from app.mumbai_suburban_police_stations import search_mumbai_suburban_police_stations
from app.sangli_police_stations import search_sangli_police_stations
from app.kolhapur_range_summary import get_kolhapur_range_summary
from app.kolhapur_police_stations import search_kolhapur_police_stations
from app.satara_police_stations import search_satara_police_stations
from app.solapur_rural_cctns_status import get_solapur_rural_cctns_status
from app.solapur_rural_police_stations import search_solapur_rural_police_stations
from app.chhatrapati_sambhajinagar_police_units import get_chhatrapati_sambhajinagar_police_units
from app.chhatrapati_sambhajinagar_city_stations import search_chhatrapati_sambhajinagar_city_stations
from app.mumbai_city_police_stations import search_mumbai_city_police_stations
from app.chhatrapati_sambhajinagar_rural_stations import search_chhatrapati_sambhajinagar_rural_stations

from app.csrf_protection import SameOriginCsrfMiddleware
from app.staff_mfa import (
    decrypt_totp_secret,
    generate_recovery_codes,
    new_totp_secret,
    provisioning_uri,
)
from app.staff_mfa_store import (
    accept_totp_counter,
    confirm_enrollment,
    consume_recovery_code,
    ensure_staff_mfa_schema,
    mfa_status,
    replace_recovery_codes,
    store_pending_enrollment,
)
from app.staff_mfa_auth import session_has_recent_mfa
from cryptography.fernet import Fernet

from app.runtime_config import (
    BASE,
    _ACCOUNT_DB,
    _PERSISTENT_DATA_DIR,
    _TRANSLATION_MODEL_LOCK,
    _TRANSLATION_MODELS,
)

app = FastAPI(title="BharatLegal AI", version="0.3.0", description="India-focused legal workflow assistant")
app.add_middleware(SameOriginCsrfMiddleware)

# Persistent user accounts and cloud-synchronised matter records.
import sqlite3, secrets, hashlib, hmac, time, re, ipaddress
from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
from pydantic import BaseModel, Field


@app.get("/api/police-fir/chhatrapati-sambhajinagar-rural-stations")
def chhatrapati_sambhajinagar_rural_stations(q: str = ""):
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_chhatrapati_sambhajinagar_rural_stations(q)


@app.get("/api/police-fir/chhatrapati-sambhajinagar-units")
def chhatrapati_sambhajinagar_police_units():
    return get_chhatrapati_sambhajinagar_police_units()


@app.get("/api/police-fir/solapur-rural-stations")
def solapur_rural_police_stations(q: str = ""):
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_solapur_rural_police_stations(q)


@app.get("/api/police-fir/solapur-rural-cctns-status")
def solapur_rural_cctns_status():
    return get_solapur_rural_cctns_status()


@app.get("/api/police-fir/kolhapur-range-summary")
def kolhapur_range_summary(district: str = ""):
    """Official district station counts and SP office contacts for Kolhapur Range."""
    if len(district) > 100:
        raise HTTPException(422, "District filter is too long.")
    return get_kolhapur_range_summary(district)


@app.get("/api/police-fir/maharashtra-directory")
def police_fir_maharashtra_directory(q: str = "", district: str = ""):
    """Unified in-app search across district police directories already transcribed."""
    if len(q) > 100 or len(district) > 100:
        raise HTTPException(422, "Search filter is too long.")
    query = q.strip()
    district_filter = district.strip().casefold()
    datasets = [
        ("Thane", lambda: search_thane_police_stations(query, "")),
        ("Pune Rural", lambda: search_pune_rural_stations(query)),
        ("Nashik", lambda: search_nashik_police_stations(query, "")),
        ("Dhule and Jalgaon", lambda: search_dhule_jalgaon_police_stations(query, "")),
        ("Ahilyanagar", lambda: search_ahilyanagar_police_stations(query)),
        ("Beed", lambda: search_beed_police_stations(query)),
        ("Jalna", lambda: search_jalna_police_stations(query)),
        ("Nanded", lambda: search_nanded_police_stations(query)),
        ("Washim", lambda: search_washim_police_stations(query)),
        ("Akola", lambda: search_akola_police_stations(query)),
        ("Amravati Rural", lambda: search_amravati_rural_police_stations(query)),
        ("Amravati City", lambda: search_amravati_city_police_stations(query)),
        ("Buldhana", lambda: search_buldhana_police_stations(query)),
        ("Yavatmal", lambda: search_yavatmal_police_stations(query)),
        ("Parbhani", lambda: search_parbhani_police_stations(query)),
        ("Dharashiv", lambda: search_dharashiv_police_stations(query)),
        ("Latur", lambda: search_latur_police_stations(query)),
        ("Nandurbar", lambda: search_nandurbar_police_stations(query)),
        ("Bhandara", lambda: search_bhandara_police_stations(query)),
        ("Gondia", lambda: search_gondia_police_stations(query)),
        ("Chandrapur", lambda: search_chandrapur_police_stations(query)),
        ("Wardha", lambda: search_wardha_police_stations(query)),
        ("Nagpur Rural", lambda: search_nagpur_rural_police_stations(query)),
        ("Nagpur City", lambda: search_nagpur_city_police_stations(query)),
        ("Gadchiroli", lambda: search_gadchiroli_police_directory(query)),
        ("Ratnagiri", lambda: search_ratnagiri_police_stations(query)),
        ("Raigad", lambda: search_raigad_police_stations(query)),
        ("Sindhudurg", lambda: search_sindhudurg_police_stations(query)),
        ("Palghar", lambda: search_palghar_police_stations(query)),
        ("Mumbai Suburban", lambda: search_mumbai_suburban_police_stations(query)),
        ("Sangli", lambda: search_sangli_police_stations(query)),
        ("Kolhapur", lambda: search_kolhapur_police_stations(query)),
        ("Satara", lambda: search_satara_police_stations(query)),
        ("Chhatrapati Sambhajinagar City", lambda: search_chhatrapati_sambhajinagar_city_stations(query)),
        ("Mumbai City", lambda: search_mumbai_city_police_stations(query)),
        ("Chhatrapati Sambhajinagar Rural", lambda: search_chhatrapati_sambhajinagar_rural_stations(query)),
        ("Solapur Rural", lambda: search_solapur_rural_police_stations(query)),
        ("Pune City", lambda: search_pune_city_smartcity_station_references(query)),
        ("Solapur City", lambda: search_solapur_city_station_references(query)),
    ]
    records = []
    source_urls = set()
    notices = []
    for dataset_name, search_fn in datasets:
        result = search_fn()
        for url in result.get("source_urls", []):
            source_urls.add(url)
        for key in ("source_url", "source", "org_source_url", "phone_source_url",
                    "additional_source_url", "approved_source_url", "jurisdiction_update_source_url"):
            value = result.get(key)
            if isinstance(value, str) and value.startswith("https://"):
                source_urls.add(value)
        for source in result.get("sources", []):
            source_url = source.get("url") if isinstance(source, dict) else None
            if isinstance(source_url, str) and source_url.startswith("https://"):
                source_urls.add(source_url)
        if result.get("notice"):
            notices.append({"dataset": dataset_name, "notice": result["notice"]})
        source_records = result.get("records")
        if source_records is None:
            # City reference modules use a `stations` field and retain their
            # source-specific record_type; adapt them without merging sources.
            source_records = result.get("stations", [])
        for record in source_records:
            row = dict(record)
            row.setdefault("dataset", dataset_name)
            row.setdefault("record_type", "public_police_directory_entry")
            row.setdefault("completeness", "source_specific_snapshot")
            row.setdefault("district", result.get("district", dataset_name))
            row_district = str(row.get("district", dataset_name))
            if district_filter and district_filter not in row_district.casefold() and district_filter not in dataset_name.casefold():
                continue
            records.append(row)
    records.sort(key=lambda item: (str(item.get("district", item.get("dataset", ""))).casefold(),
                                   str(item.get("name", "")).casefold()))
    return {
        "jurisdiction": "Maharashtra",
        "query": query,
        "district_filter": district,
        "count": len(records),
        "datasets_searched": len(datasets),
        "records": records,
        "source_urls": sorted(source_urls),
        "dataset_notices": notices,
        "notice": (
            "Unified search across existing public directory snapshots only. Entries have "
            "different source coverage and may be partial, historical or organised by a "
            "police unit rather than a revenue district. This is not a complete statewide "
            "station census, live station-status feed or live FIR/CCTNS search."
        ),
    }


@app.get("/api/police-fir/maharashtra-coverage")
def police_fir_maharashtra_coverage():
    """Return transparent 36-district police directory coverage and known gaps."""
    return maharashtra_police_coverage()


@app.get("/api/police-fir/sources")
def police_fir_sources():
    """List official public police portals; no FIR records are scraped or ingested."""
    return public_police_catalogue()


@app.get("/api/police-fir/units")
def police_fir_units(q: str = ""):
    """Search the published Maharashtra police unit website directory in-app."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return list_maharashtra_police_units(q)


@app.get("/api/police-fir/stations")
def police_fir_stations(q: str = "", organisation: str = ""):
    """Search the limited Thane district station list published by the district authority."""
    if len(q) > 100 or len(organisation) > 100:
        raise HTTPException(422, "Search filter is too long.")
    return search_thane_police_stations(q, organisation)

@app.get("/api/police-fir/pune-rural-stations")
def police_fir_pune_rural_stations(q: str = ""):
    """Search the official Pune Rural Police station directory in-app."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_pune_rural_stations(q)


@app.get("/api/police-fir/pune-city-contacts")
def police_fir_pune_city_contacts():
    """Return public help contacts published by Pune City Police."""
    return pune_city_police_contacts()


@app.get("/api/police-fir/solapur-city-station-references")
def police_fir_solapur_city_station_references(q: str = ""):
    """Search source-labelled Solapur City police station references."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_solapur_city_station_references(q)


@app.get("/api/police-fir/pune-city-station-references")
def police_fir_pune_city_station_references(q: str = ""):
    """Search historical, non-exhaustive Pune City police facility references."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_pune_city_smartcity_station_references(q)


@app.get("/api/police-fir/nashik-stations")
def police_fir_nashik_stations(q: str = "", organisation: str = ""):
    """Search Nashik City and Nashik Rural stations from district government directories."""
    if len(q) > 100 or len(organisation) > 100:
        raise HTTPException(422, "Search filter is too long.")
    return search_nashik_police_stations(q, organisation)


@app.get("/api/police-fir/dhule-jalgaon-stations")
def police_fir_dhule_jalgaon_stations(q: str = "", district: str = ""):
    """Search district-government station directories for Dhule and Jalgaon."""
    if len(q) > 100 or len(district) > 100:
        raise HTTPException(422, "Search filter is too long.")
    return search_dhule_jalgaon_police_stations(q, district)


@app.get("/api/police-fir/ahilyanagar-stations")
def police_fir_ahilyanagar_stations(q: str = ""):
    """Search police stations listed by Ahilyanagar District Administration."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_ahilyanagar_police_stations(q)


@app.get("/api/police-fir/beed-stations")
def police_fir_beed_stations(q: str = ""):
    """Search the Beed District Government police station directory."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_beed_police_stations(q)


@app.get("/api/police-fir/jalna-stations")
def police_fir_jalna_stations(q: str = ""):
    """Search the official Jalna Police station selector and published contacts."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_jalna_police_stations(q)


@app.get("/api/police-fir/bhandara-stations")
def police_fir_bhandara_stations(q: str = ""):
    """Search Bhandara District Police official station directory."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_bhandara_police_stations(q)


@app.get("/api/police-fir/nagpur-city-stations")
def police_fir_nagpur_city_stations(q: str = ""):
    """Search Nagpur City Police public station directory."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_nagpur_city_police_stations(q)


@app.get("/api/police-fir/nagpur-rural-stations")
def police_fir_nagpur_rural_stations(q: str = ""):
    """Search Nagpur Rural Police organisational station directory."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_nagpur_rural_police_stations(q)


@app.get("/api/police-fir/wardha-stations")
def police_fir_wardha_stations(q: str = ""):
    """Search Wardha Police station contact directory."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_wardha_police_stations(q)


@app.get("/api/police-fir/chandrapur-stations")
def police_fir_chandrapur_stations(q: str = ""):
    """Search Chandrapur Police station directory."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_chandrapur_police_stations(q)


@app.get("/api/police-fir/gondia-stations")
def police_fir_gondia_stations(q: str = ""):
    """Search Gondia Police official organisational station directory."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_gondia_police_stations(q)


@app.get("/api/police-fir/nandurbar-stations")
def police_fir_nandurbar_stations(q: str = ""):
    """Search Nandurbar Police official organisational and station contact directory."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_nandurbar_police_stations(q)


@app.get("/api/police-fir/nanded-stations")
def police_fir_nanded_stations(q: str = ""):
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_nanded_police_stations(q)


@app.get("/api/police-fir/washim-stations")
def police_fir_washim_stations(q: str = ""):
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_washim_police_stations(q)


@app.get("/api/police-fir/akola-stations")
def police_fir_akola_stations(q: str = ""):
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_akola_police_stations(q)


@app.get("/api/police-fir/amravati-rural-stations")
def police_fir_amravati_rural_stations(q: str = ""):
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_amravati_rural_police_stations(q)


@app.get("/api/police-fir/amravati-city-stations")
def police_fir_amravati_city_stations(q: str = ""):
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_amravati_city_police_stations(q)


@app.get("/api/police-fir/buldhana-stations")
def police_fir_buldhana_stations(q: str = ""):
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_buldhana_police_stations(q)


@app.get("/api/police-fir/hingoli-fir-station-index")
def police_fir_hingoli_station_index(q: str = ""):
    """Search third-party indexed FIR station filters for Hingoli; not an official roster."""
    return search_hingoli_fir_station_index(q)


@app.get("/api/police-fir/yavatmal-stations")
def police_fir_yavatmal_stations(q: str = ""):
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_yavatmal_police_stations(q)


@app.get("/api/police-fir/parbhani-stations")
def police_fir_parbhani_stations(q: str = ""):
    """Search the official Parbhani Police station selector directory."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_parbhani_police_stations(q)


@app.get("/api/police-fir/dharashiv-stations")
def police_fir_dharashiv_stations(q: str = ""):
    """Search the official Dharashiv Police organisational station directory."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_dharashiv_police_stations(q)


@app.get("/api/police-fir/latur-stations")
def police_fir_latur_stations(q: str = ""):
    """Search the Latur Police organisational station directory."""
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long.")
    return search_latur_police_stations(q)

class PoliceFIRTimelineEventCreate(BaseModel):
    event_date: str = Field(min_length=10, max_length=10)
    description: str = Field(min_length=4, max_length=2000)
    source_document_id: str = Field(default="", max_length=80)
    source_brief_id: str = Field(default="", max_length=80)
    confirmation_note: str = Field(default="", max_length=1000)


class PoliceFIRDocumentChecklistItem(BaseModel):
    document_type: str = Field(min_length=2, max_length=120)
    status: str = Field(default="required", min_length=1, max_length=30)
    source_document_id: str = Field(default="", max_length=80)
    notes: str = Field(default="", max_length=1000)


class PoliceFIRRecordCreate(BaseModel):
    jurisdiction: str = Field(min_length=2, max_length=80)
    district: str = Field(min_length=2, max_length=100)
    police_station: str = Field(default="", max_length=120)
    fir_number: str = Field(min_length=1, max_length=80)
    year: int = Field(ge=1900, le=2100)
    incident_date: str = Field(default="", max_length=30)
    acts_sections: str = Field(default="", max_length=1200)
    allegation_summary: str = Field(default="", max_length=5000)
    source_name: str = Field(min_length=2, max_length=200)
    source_reference: str = Field(default="", max_length=500)
    access_basis: str = Field(min_length=8, max_length=500)


def _police_fir_tables(conn):
    conn.executescript("""
      CREATE TABLE IF NOT EXISTS police_fir_records (
        id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        jurisdiction TEXT NOT NULL, district TEXT NOT NULL, police_station TEXT NOT NULL DEFAULT '',
        fir_number TEXT NOT NULL, year INTEGER NOT NULL, incident_date TEXT NOT NULL DEFAULT '',
        acts_sections TEXT NOT NULL DEFAULT '', allegation_summary TEXT NOT NULL DEFAULT '',
        source_name TEXT NOT NULL, source_reference TEXT NOT NULL DEFAULT '', access_basis TEXT NOT NULL,
        created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
        UNIQUE(user_id, jurisdiction, district, fir_number, year)
      );
      CREATE INDEX IF NOT EXISTS idx_police_fir_lookup
        ON police_fir_records(user_id, jurisdiction, district, year, fir_number);
      CREATE TABLE IF NOT EXISTS police_fir_audit (
        id TEXT PRIMARY KEY, user_id TEXT NOT NULL, record_id TEXT NOT NULL,
        action TEXT NOT NULL, created_at TEXT NOT NULL
      );
    """)


def _police_fir_audit(conn, user_id: str, record_id: str, action: str):
    conn.execute("INSERT INTO police_fir_audit(id,user_id,record_id,action,created_at) VALUES(?,?,?,?,?)",
                 (secrets.token_urlsafe(16), user_id, record_id, action, datetime.now(timezone.utc).isoformat()))


@app.post("/api/police-fir/records")
def police_fir_record_create(body: PoliceFIRRecordCreate, request: Request):
    user = _require_privacy_consent(request, "police_fir_storage")
    values = body.model_dump()
    record_id = secrets.token_urlsafe(18)
    now = datetime.now(timezone.utc).isoformat()
    with _account_db() as conn:
        _police_fir_tables(conn)
        try:
            conn.execute("""INSERT INTO police_fir_records
              (id,user_id,jurisdiction,district,police_station,fir_number,year,incident_date,
               acts_sections,allegation_summary,source_name,source_reference,access_basis,created_at,updated_at)
              VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
              (record_id,user["id"],values["jurisdiction"].strip(),values["district"].strip(),
               values["police_station"].strip(),values["fir_number"].strip(),values["year"],
               values["incident_date"].strip(),values["acts_sections"].strip(),
               values["allegation_summary"].strip(),values["source_name"].strip(),
               values["source_reference"].strip(),values["access_basis"].strip(),now,now))
        except sqlite3.IntegrityError:
            raise HTTPException(409, "This FIR reference is already saved in your account.")
        _police_fir_audit(conn,user["id"],record_id,"created")
    return {"ok":True,"record_id":record_id,"message":"Saved to your private FIR workspace."}


@app.get("/api/police-fir/records")
def police_fir_record_search(request: Request, q: str = "", jurisdiction: str = "",
                              district: str = "", year: int | None = None, limit: int = 50):
    user = _require_privacy_consent(request, "police_fir_storage")
    if len(q)>120 or len(jurisdiction)>80 or len(district)>100:
        raise HTTPException(422,"Search filter is too long.")
    limit=max(1,min(limit,100))
    clauses=["user_id=?"]; args=[user["id"]]
    if jurisdiction: clauses.append("jurisdiction LIKE ?"); args.append("%"+jurisdiction.strip()+"%")
    if district: clauses.append("district LIKE ?"); args.append("%"+district.strip()+"%")
    if year is not None: clauses.append("year=?"); args.append(year)
    if q.strip():
        clauses.append("(fir_number LIKE ? OR police_station LIKE ? OR acts_sections LIKE ? OR allegation_summary LIKE ? OR source_name LIKE ?)")
        args.extend(["%"+q.strip()+"%"]*5)
    with _account_db() as conn:
        _police_fir_tables(conn)
        rows=conn.execute("SELECT id,jurisdiction,district,police_station,fir_number,year,incident_date,acts_sections,allegation_summary,source_name,source_reference,created_at,updated_at FROM police_fir_records WHERE "+" AND ".join(clauses)+" ORDER BY year DESC,updated_at DESC LIMIT ?",(*args,limit)).fetchall()
        for row in rows: _police_fir_audit(conn,user["id"],row["id"],"viewed")
    return {"count":len(rows),"records":[dict(row) for row in rows],
            "notice":"Account-private records only. FIR contents are allegations, not proof of guilt."}


class PoliceFIRLegalHoldCreate(BaseModel):
    record_id: str = Field(min_length=1, max_length=100)
    reason: str = Field(min_length=10, max_length=2000)
    reference: str = Field(default="", max_length=160)


class PoliceFIRLegalHoldRelease(BaseModel):
    release_note: str = Field(min_length=10, max_length=2000)


def _police_fir_legal_hold_schema(conn):
    conn.executescript("""
      CREATE TABLE IF NOT EXISTS police_fir_legal_holds(
        id TEXT PRIMARY KEY, record_id TEXT NOT NULL, user_id TEXT NOT NULL,
        reason TEXT NOT NULL, reference TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','released')),
        created_by TEXT NOT NULL, created_at TEXT NOT NULL,
        released_by TEXT, released_at TEXT, release_note TEXT NOT NULL DEFAULT ''
      );
      CREATE INDEX IF NOT EXISTS idx_police_fir_legal_holds_record
        ON police_fir_legal_holds(record_id,user_id,status);
      CREATE TABLE IF NOT EXISTS police_fir_legal_hold_audit(
        id INTEGER PRIMARY KEY AUTOINCREMENT, hold_id TEXT NOT NULL,
        actor TEXT NOT NULL, action TEXT NOT NULL, note TEXT NOT NULL,
        created_at TEXT NOT NULL
      );
      CREATE INDEX IF NOT EXISTS idx_police_fir_legal_hold_audit
        ON police_fir_legal_hold_audit(hold_id,id);
      CREATE TRIGGER IF NOT EXISTS police_fir_legal_hold_audit_no_update
        BEFORE UPDATE ON police_fir_legal_hold_audit
        BEGIN SELECT RAISE(ABORT,'FIR legal hold audit is append-only'); END;
      CREATE TRIGGER IF NOT EXISTS police_fir_legal_hold_audit_no_delete
        BEFORE DELETE ON police_fir_legal_hold_audit
        BEGIN SELECT RAISE(ABORT,'FIR legal hold audit is append-only'); END;
    """)


@app.post("/api/privacy/admin/police-fir-legal-holds")
def police_fir_legal_hold_create(body: PoliceFIRLegalHoldCreate, request: Request):
    actor = _privacy_admin_authorized(request)
    hold_id = secrets.token_urlsafe(18)
    now = datetime.now(timezone.utc).isoformat()
    with _account_db() as conn:
        _police_fir_tables(conn)
        _police_fir_legal_hold_schema(conn)
        conn.execute("BEGIN IMMEDIATE")
        record = conn.execute(
            "SELECT id,user_id FROM police_fir_records WHERE id=?",
            (body.record_id,)
        ).fetchone()
        if not record:
            raise HTTPException(404, "FIR record not found.")
        conn.execute(
            """INSERT INTO police_fir_legal_holds
               (id,record_id,user_id,reason,reference,status,created_by,created_at)
               VALUES(?,?,?,?,?,'active',?,?)""",
            (hold_id,record["id"],record["user_id"],body.reason.strip(),
             body.reference.strip(),actor,now)
        )
        conn.execute(
            """INSERT INTO police_fir_legal_hold_audit
               (hold_id,actor,action,note,created_at) VALUES(?,?,?,?,?)""",
            (hold_id,actor,"hold_created",body.reason.strip(),now)
        )
    return {"ok":True,"hold_id":hold_id,"record_id":body.record_id,"status":"active"}


@app.get("/api/privacy/admin/police-fir-legal-holds")
def police_fir_legal_hold_list(request: Request, status: str = "active"):
    _privacy_admin_authorized(request)
    if status not in {"active","released","all"}:
        raise HTTPException(422,"Status must be active, released or all.")
    with _account_db() as conn:
        _police_fir_legal_hold_schema(conn)
        query = """SELECT id,record_id,user_id,reason,reference,status,created_by,
                          created_at,released_by,released_at,release_note
                   FROM police_fir_legal_holds"""
        args = ()
        if status != "all":
            query += " WHERE status=?"
            args = (status,)
        rows = conn.execute(query + " ORDER BY created_at DESC LIMIT 500",args).fetchall()
    return {"items":[dict(row) for row in rows]}


@app.post("/api/privacy/admin/police-fir-legal-holds/{hold_id}/release")
def police_fir_legal_hold_release(hold_id: str, body: PoliceFIRLegalHoldRelease, request: Request):
    actor = _privacy_admin_authorized(request)
    now = datetime.now(timezone.utc).isoformat()
    with _account_db() as conn:
        _police_fir_legal_hold_schema(conn)
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute(
            "SELECT status FROM police_fir_legal_holds WHERE id=?",(hold_id,)
        ).fetchone()
        if not row:
            raise HTTPException(404,"FIR legal hold not found.")
        if row["status"] != "active":
            raise HTTPException(409,"Only an active FIR legal hold can be released.")
        conn.execute(
            """UPDATE police_fir_legal_holds
               SET status='released',released_by=?,released_at=?,release_note=? WHERE id=?""",
            (actor,now,body.release_note.strip(),hold_id)
        )
        conn.execute(
            """INSERT INTO police_fir_legal_hold_audit
               (hold_id,actor,action,note,created_at) VALUES(?,?,?,?,?)""",
            (hold_id,actor,"hold_released",body.release_note.strip(),now)
        )
    return {"ok":True,"hold_id":hold_id,"status":"released"}


@app.get("/api/privacy/admin/police-fir-legal-holds/{hold_id}/audit")
def police_fir_legal_hold_audit(hold_id: str, request: Request):
    _privacy_admin_authorized(request)
    with _account_db() as conn:
        _police_fir_legal_hold_schema(conn)
        exists = conn.execute(
            "SELECT 1 FROM police_fir_legal_holds WHERE id=?",(hold_id,)
        ).fetchone()
        if not exists:
            raise HTTPException(404,"FIR legal hold not found.")
        rows = conn.execute(
            """SELECT actor,action,note,created_at FROM police_fir_legal_hold_audit
               WHERE hold_id=? ORDER BY id""",(hold_id,)
        ).fetchall()
    return {"hold_id":hold_id,"events":[dict(row) for row in rows]}


def _ensure_police_fir_not_on_legal_hold(conn, user_id, record_id):
    active_hold = conn.execute(
        """SELECT id FROM police_fir_legal_holds
           WHERE record_id=? AND user_id=? AND status='active' LIMIT 1""",
        (record_id,user_id)
    ).fetchone()
    if active_hold:
        raise HTTPException(423, {
            "code":"LEGAL_HOLD_ACTIVE",
            "message":"This FIR record is under an active legal hold. Changes that remove or alter its evidence are blocked.",
            "hold_id":active_hold["id"]
        })


def _lock_police_fir_for_write(conn, user_id, record_id):
    """Serialize every FIR mutation against legal-hold creation and release."""
    _police_fir_tables(conn)
    _police_fir_document_schema(conn)
    _police_fir_legal_hold_schema(conn)
    conn.execute("BEGIN IMMEDIATE")
    _owned_police_fir_record(conn,user_id,record_id)
    _ensure_police_fir_not_on_legal_hold(conn,user_id,record_id)


@app.delete("/api/police-fir/records/{record_id}")
def police_fir_record_delete(record_id: str, request: Request):
    user=_require_privacy_consent(request,"police_fir_storage")
    with _account_db() as conn:
        _police_fir_tables(conn)
        _police_fir_document_schema(conn)
        _police_fir_legal_hold_schema(conn)
        # Serialize hold creation/release against deletion. The hold check happens
        # before any FIR parent or child data is changed.
        conn.execute("BEGIN IMMEDIATE")
        row=conn.execute("SELECT id FROM police_fir_records WHERE id=? AND user_id=?",(record_id,user["id"])).fetchone()
        if not row: raise HTTPException(404,"FIR record not found in your account.")
        active_hold = conn.execute(
            """SELECT id FROM police_fir_legal_holds
               WHERE record_id=? AND user_id=? AND status='active' LIMIT 1""",
            (record_id,user["id"])
        ).fetchone()
        if active_hold:
            raise HTTPException(423, {
                "code":"LEGAL_HOLD_ACTIVE",
                "message":"This FIR record is under an active legal hold and cannot be deleted.",
                "hold_id":active_hold["id"]
            })
        # A deleted private FIR must not leave downloadable attachments or saved
        # AI briefs orphaned in the account database. Keep append-only audit events.
        document_rows = conn.execute(
            "SELECT id FROM police_fir_documents WHERE record_id=? AND user_id=?",
            (record_id,user["id"])
        ).fetchall()
        for document in document_rows:
            conn.execute("""INSERT INTO police_fir_document_audit
                (document_id,user_id,record_id,action,created_at) VALUES(?,?,?,?,?)""",
                (document["id"],user["id"],record_id,"parent_record_deleted",datetime.now(timezone.utc).isoformat()))
        now = datetime.now(timezone.utc).isoformat()
        checklist_update = conn.execute(
            "UPDATE police_fir_document_checklist SET deleted_at=?,updated_at=? "
            "WHERE record_id=? AND user_id=? AND deleted_at IS NULL",
            (now,now,record_id,user["id"])
        )
        if checklist_update.rowcount:
            _police_fir_audit(conn,user["id"],record_id,"document_checklist_items_parent_deleted")
        conn.execute("UPDATE police_fir_timeline_events SET deleted_at=? WHERE record_id=? AND user_id=? AND deleted_at IS NULL",
                     (now,record_id,user["id"]))
        conn.execute("DELETE FROM police_fir_briefs WHERE record_id=? AND user_id=?",(record_id,user["id"]))
        conn.execute("DELETE FROM police_fir_documents WHERE record_id=? AND user_id=?",(record_id,user["id"]))
        conn.execute("DELETE FROM police_fir_records WHERE id=? AND user_id=?",(record_id,user["id"]))
        _police_fir_audit(conn,user["id"],record_id,"deleted")
    return {"ok":True,"message":"Record deleted from your private workspace."}


@app.get("/api/police-fir/records/{record_id}/audit")
def police_fir_record_audit(record_id: str, request: Request):
    user=_require_privacy_consent(request,"police_fir_storage")
    with _account_db() as conn:
        _police_fir_tables(conn)
        exists=conn.execute("SELECT 1 FROM police_fir_records WHERE id=? AND user_id=?",(record_id,user["id"])).fetchone()
        if not exists: raise HTTPException(404,"FIR record not found in your account.")
        rows=conn.execute("SELECT action,created_at FROM police_fir_audit WHERE record_id=? AND user_id=? ORDER BY created_at DESC",(record_id,user["id"])).fetchall()
    return {"record_id":record_id,"events":[dict(row) for row in rows]}


def _police_fir_document_schema(conn):
    conn.executescript("""
      CREATE TABLE IF NOT EXISTS police_fir_documents(
        id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        record_id TEXT NOT NULL, filename TEXT NOT NULL, content_type TEXT NOT NULL,
        size_bytes INTEGER NOT NULL, sha256 TEXT NOT NULL, encrypted_content BLOB NOT NULL,
        status TEXT NOT NULL DEFAULT 'active', created_at TEXT NOT NULL, deleted_at TEXT
      );
      CREATE INDEX IF NOT EXISTS idx_police_fir_documents_owner
        ON police_fir_documents(user_id,record_id,status,created_at);
      CREATE TABLE IF NOT EXISTS police_fir_document_audit(
        id INTEGER PRIMARY KEY AUTOINCREMENT, document_id TEXT NOT NULL, user_id TEXT NOT NULL,
        record_id TEXT NOT NULL, action TEXT NOT NULL, created_at TEXT NOT NULL
      );
      CREATE TABLE IF NOT EXISTS police_fir_briefs(
        id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        record_id TEXT NOT NULL, source_document_id TEXT NOT NULL,
        analysis TEXT NOT NULL, metadata TEXT NOT NULL, created_at TEXT NOT NULL
      );
      CREATE INDEX IF NOT EXISTS idx_police_fir_briefs_owner
        ON police_fir_briefs(user_id,record_id,created_at);
      CREATE TABLE IF NOT EXISTS police_fir_timeline_events(
        id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        record_id TEXT NOT NULL, event_date TEXT NOT NULL, description TEXT NOT NULL,
        source_document_id TEXT NOT NULL DEFAULT '', source_brief_id TEXT NOT NULL DEFAULT '',
        verification_status TEXT NOT NULL DEFAULT 'needs_review',
        confirmation_note TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL, deleted_at TEXT
      );
      CREATE INDEX IF NOT EXISTS idx_police_fir_timeline
        ON police_fir_timeline_events(user_id,record_id,event_date,created_at);
      CREATE TABLE IF NOT EXISTS police_fir_document_checklist(
        id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        record_id TEXT NOT NULL, document_type TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'required', source_document_id TEXT NOT NULL DEFAULT '',
        notes TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
        deleted_at TEXT
      );
      CREATE INDEX IF NOT EXISTS idx_police_fir_checklist_owner
        ON police_fir_document_checklist(user_id,record_id,deleted_at,created_at);
      CREATE TRIGGER IF NOT EXISTS police_fir_document_audit_no_update
        BEFORE UPDATE ON police_fir_document_audit BEGIN SELECT RAISE(ABORT,'FIR document audit is append-only'); END;
      CREATE TRIGGER IF NOT EXISTS police_fir_document_audit_no_delete
        BEFORE DELETE ON police_fir_document_audit BEGIN SELECT RAISE(ABORT,'FIR document audit is append-only'); END;
    """)


def _owned_police_fir_record(conn, user_id, record_id):
    row = conn.execute(
        "SELECT id FROM police_fir_records WHERE id=? AND user_id=?",
        (record_id,user_id)
    ).fetchone()
    if not row:
        raise HTTPException(404,"FIR record not found in your account.")
    return row


@app.post("/api/police-fir/records/{record_id}/documents")
async def upload_police_fir_document(record_id: str, request: Request, file: UploadFile = File(...)):
    user = _require_privacy_consent(request,"police_fir_storage")
    cipher, _ = _document_cipher()
    filename = Path(file.filename or "fir-document").name.replace("\\\\","_").replace("/","_")[:180]
    suffix = Path(filename).suffix.lower()
    allowed = {
        ".pdf": ("application/pdf", lambda b: b.startswith(b"%PDF-")),
        ".docx": ("application/vnd.openxmlformats-officedocument.wordprocessingml.document", lambda b: b.startswith(b"PK")),
        ".txt": ("text/plain", lambda b: True),
        ".png": ("image/png", lambda b: b.startswith(b"\\x89PNG\\r\\n\\x1a\\n")),
        ".jpg": ("image/jpeg", lambda b: b.startswith(b"\\xff\\xd8\\xff")),
        ".jpeg": ("image/jpeg", lambda b: b.startswith(b"\\xff\\xd8\\xff")),
    }
    if suffix not in allowed:
        raise HTTPException(415,"Supported FIR attachments: PDF, DOCX, TXT, PNG and JPEG.")
    data = await file.read(12 * 1024 * 1024 + 1)
    if not data:
        raise HTTPException(422,"The uploaded attachment is empty.")
    if len(data) > 12 * 1024 * 1024:
        raise HTTPException(413,"Maximum attachment size is 12 MB.")
    content_type, signature_check = allowed[suffix]
    if not signature_check(data):
        raise HTTPException(415,"The file content does not match its selected document type.")
    encrypted = cipher.encrypt(data)
    digest = hashlib.sha256(data).hexdigest()
    document_id = secrets.token_urlsafe(18)
    now = datetime.now(timezone.utc).isoformat()
    with _account_db() as conn:
        _lock_police_fir_for_write(conn,user["id"],record_id)
        conn.execute("""INSERT INTO police_fir_documents
          (id,user_id,record_id,filename,content_type,size_bytes,sha256,encrypted_content,created_at)
          VALUES(?,?,?,?,?,?,?,?,?)""",
          (document_id,user["id"],record_id,filename,content_type,len(data),digest,encrypted,now))
        conn.execute("""INSERT INTO police_fir_document_audit
          (document_id,user_id,record_id,action,created_at) VALUES(?,?,?,?,?)""",
          (document_id,user["id"],record_id,"uploaded",now))
    return {"ok":True,"document":{"id":document_id,"record_id":record_id,"filename":filename,
            "content_type":content_type,"size_bytes":len(data),"sha256":digest,"created_at":now}}


@app.get("/api/police-fir/records/{record_id}/documents")
def list_police_fir_documents(record_id: str, request: Request):
    user = _require_privacy_consent(request,"police_fir_storage")
    with _account_db() as conn:
        _police_fir_document_schema(conn)
        _owned_police_fir_record(conn,user["id"],record_id)
        rows = conn.execute("""SELECT id,filename,content_type,size_bytes,sha256,created_at
          FROM police_fir_documents WHERE user_id=? AND record_id=? AND status='active'
          ORDER BY created_at DESC""",(user["id"],record_id)).fetchall()
        for row in rows:
            conn.execute("""INSERT INTO police_fir_document_audit
              (document_id,user_id,record_id,action,created_at) VALUES(?,?,?,?,?)""",
              (row["id"],user["id"],record_id,"listed",datetime.now(timezone.utc).isoformat()))
    return {"documents":[dict(row) for row in rows]}


@app.get("/api/police-fir/records/{record_id}/documents/{document_id}/download")
def download_police_fir_document(record_id: str, document_id: str, request: Request):
    user = _require_privacy_consent(request,"police_fir_storage")
    cipher, invalid_token = _document_cipher()
    with _account_db() as conn:
        _police_fir_document_schema(conn)
        _owned_police_fir_record(conn,user["id"],record_id)
        row = conn.execute("""SELECT * FROM police_fir_documents
          WHERE id=? AND record_id=? AND user_id=? AND status='active'""",
          (document_id,record_id,user["id"])).fetchone()
        if not row:
            raise HTTPException(404,"FIR attachment not found.")
        try:
            data = cipher.decrypt(bytes(row["encrypted_content"]))
        except invalid_token:
            raise HTTPException(503,"Attachment could not be decrypted. Contact the operator.")
        if not hmac.compare_digest(hashlib.sha256(data).hexdigest(),row["sha256"]):
            raise HTTPException(500,"Attachment integrity check failed.")
        conn.execute("""INSERT INTO police_fir_document_audit
          (document_id,user_id,record_id,action,created_at) VALUES(?,?,?,?,?)""",
          (document_id,user["id"],record_id,"downloaded",datetime.now(timezone.utc).isoformat()))
    safe_name = re.sub(r"[^A-Za-z0-9._-]","_",row["filename"])[:180] or "fir-attachment"
    return Response(content=data,media_type=row["content_type"],
        headers={"Content-Disposition":f'attachment; filename="{safe_name}"',"Cache-Control":"no-store"})


@app.get("/api/police-fir/records/{record_id}/briefs")
def list_police_fir_briefs(record_id: str, request: Request):
    user = _require_privacy_consent(request,"police_fir_storage")
    with _account_db() as conn:
        _police_fir_document_schema(conn)
        _owned_police_fir_record(conn,user["id"],record_id)
        conn.execute("""CREATE TABLE IF NOT EXISTS police_fir_briefs(
            id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            record_id TEXT NOT NULL, source_document_id TEXT NOT NULL,
            analysis TEXT NOT NULL, metadata TEXT NOT NULL, created_at TEXT NOT NULL)""")
        rows = conn.execute("""SELECT b.id,b.source_document_id,b.analysis,b.metadata,b.created_at,d.filename
            FROM police_fir_briefs b LEFT JOIN police_fir_documents d
            ON d.id=b.source_document_id AND d.user_id=b.user_id
            WHERE b.user_id=? AND b.record_id=? ORDER BY b.created_at DESC LIMIT 50""",
            (user["id"],record_id)).fetchall()
    return {"record_id":record_id,"briefs":[dict(row) for row in rows]}


@app.get("/api/police-fir/records/{record_id}/timeline")
def get_police_fir_timeline(record_id: str, request: Request):
    user = _require_privacy_consent(request,"police_fir_storage")
    with _account_db() as conn:
        _police_fir_tables(conn)
        _police_fir_document_schema(conn)
        _owned_police_fir_record(conn,user["id"],record_id)
        rows = conn.execute("""SELECT e.id,e.event_date,e.description,e.source_document_id,
            e.source_brief_id,e.verification_status,e.confirmation_note,e.created_at,
            d.filename AS source_filename
            FROM police_fir_timeline_events e LEFT JOIN police_fir_documents d
            ON d.id=e.source_document_id AND d.user_id=e.user_id
            WHERE e.user_id=? AND e.record_id=? AND e.deleted_at IS NULL
            ORDER BY e.event_date ASC,e.created_at ASC LIMIT 250""",
            (user["id"],record_id)).fetchall()
    return {"record_id":record_id,"events":[dict(row) for row in rows],
            "notice":"Dates extracted from documents are suggestions until a user verifies them. This chronology is not a court-certified record."}


@app.post("/api/police-fir/records/{record_id}/timeline")
def add_police_fir_timeline_event(record_id: str, body: PoliceFIRTimelineEventCreate, request: Request):
    user = _require_privacy_consent(request,"police_fir_storage")
    try:
        parsed_date = datetime.strptime(body.event_date,"%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(422,"Enter the event date in YYYY-MM-DD format.")
    if not body.description.strip():
        raise HTTPException(422,"Describe the event.")
    status = "user_confirmed" if body.confirmation_note.strip() else "needs_review"
    now = datetime.now(timezone.utc).isoformat()
    event_id = secrets.token_urlsafe(18)
    with _account_db() as conn:
        _lock_police_fir_for_write(conn,user["id"],record_id)
        if body.source_document_id:
            source = conn.execute("""SELECT id FROM police_fir_documents WHERE id=? AND
                record_id=? AND user_id=? AND status='active'""",
                (body.source_document_id,record_id,user["id"])).fetchone()
            if not source: raise HTTPException(404,"Source attachment not found in this private FIR.")
        if body.source_brief_id:
            brief = conn.execute("""SELECT id FROM police_fir_briefs WHERE id=? AND
                record_id=? AND user_id=?""",
                (body.source_brief_id,record_id,user["id"])).fetchone()
            if not brief: raise HTTPException(404,"Source brief not found in this private FIR.")
        conn.execute("""INSERT INTO police_fir_timeline_events
            (id,user_id,record_id,event_date,description,source_document_id,source_brief_id,
             verification_status,confirmation_note,created_at)
            VALUES(?,?,?,?,?,?,?,?,?,?)""",
            (event_id,user["id"],record_id,parsed_date.isoformat(),body.description.strip(),
             body.source_document_id,body.source_brief_id,status,body.confirmation_note.strip(),now))
        _police_fir_audit(conn,user["id"],record_id,"timeline_event_added")
    return {"ok":True,"event_id":event_id,"verification_status":status,
            "message":"Timeline event saved." if status=="user_confirmed" else "Event saved as unverified; review its source before relying on it."}


@app.post("/api/police-fir/records/{record_id}/timeline/extract")
def extract_police_fir_timeline(record_id: str, request: Request):
    user = _require_privacy_consent(request,"police_fir_storage")
    # Extract only date strings already present in saved AI briefs. No new AI
    # inference: each result remains a review candidate with a traceable brief.
    date_patterns = [
        re.compile(r"(?<!\d)(20\d{2})-(0[1-9]|1[0-2])-([0-2]\d|3[01])(?!\d)"),
        re.compile(r"(?<!\d)(0?[1-9]|[12]\d|3[01])[./-](0?[1-9]|1[0-2])[./-](20\d{2})(?!\d)"),
        re.compile(r"(?i)\b(0?[1-9]|[12]\d|3[01])\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+(20\d{2})\b")
    ]
    month_names = {name.lower():index for index,name in enumerate(
        ("January","February","March","April","May","June","July","August","September","October","November","December"),1)}
    now = datetime.now(timezone.utc).isoformat()
    added = 0
    with _account_db() as conn:
        _lock_police_fir_for_write(conn,user["id"],record_id)
        briefs = conn.execute("""SELECT id,source_document_id,analysis FROM police_fir_briefs
            WHERE user_id=? AND record_id=? ORDER BY created_at DESC LIMIT 50""",
            (user["id"],record_id)).fetchall()
        for brief in briefs:
            for line in brief["analysis"].splitlines():
                candidate = line.strip(" -*•\t")
                if not candidate or len(candidate)>2000: continue
                match = next((m for pattern in date_patterns if (m:=pattern.search(candidate))),None)
                if not match: continue
                try:
                    if len(match.group(1))==4:
                        event_date = datetime.strptime(match.group(0),"%Y-%m-%d").date().isoformat()
                    elif match.re is date_patterns[1]:
                        day,month,year = match.groups()
                        event_date = datetime(int(year),int(month),int(day)).date().isoformat()
                    else:
                        day,month,year = match.groups()
                        event_date = datetime(int(year),month_names[month.lower()],int(day)).date().isoformat()
                except (ValueError,TypeError):
                    continue
                description = candidate[:1000]
                duplicate = conn.execute("""SELECT 1 FROM police_fir_timeline_events
                    WHERE user_id=? AND record_id=? AND source_brief_id=? AND event_date=?
                    AND description=? AND deleted_at IS NULL""",
                    (user["id"],record_id,brief["id"],event_date,description)).fetchone()
                if duplicate: continue
                conn.execute("""INSERT INTO police_fir_timeline_events
                    (id,user_id,record_id,event_date,description,source_document_id,source_brief_id,
                     verification_status,confirmation_note,created_at)
                    VALUES(?,?,?,?,?,?,?,'needs_review','',?)""",
                    (secrets.token_urlsafe(18),user["id"],record_id,event_date,description,
                     brief["source_document_id"],brief["id"],now))
                added += 1
        if added: _police_fir_audit(conn,user["id"],record_id,"timeline_candidates_extracted")
    return {"record_id":record_id,"candidates_added":added,
            "notice":"These are date candidates copied from saved AI briefs, not verified facts. Check each against the original document."}


@app.post("/api/police-fir/records/{record_id}/timeline/{event_id}/confirm")
def confirm_police_fir_timeline_event(record_id: str, event_id: str, body: dict, request: Request):
    user = _require_privacy_consent(request,"police_fir_storage")
    note = str(body.get("confirmation_note","")).strip() if isinstance(body,dict) else ""
    if len(note)<8 or len(note)>1000:
        raise HTTPException(422,"Add a short note confirming what source you checked (8–1,000 characters).")
    with _account_db() as conn:
        _lock_police_fir_for_write(conn,user["id"],record_id)
        cursor = conn.execute("""UPDATE police_fir_timeline_events SET verification_status='user_confirmed',
            confirmation_note=? WHERE id=? AND record_id=? AND user_id=? AND deleted_at IS NULL""",
            (note,event_id,record_id,user["id"]))
        if cursor.rowcount!=1: raise HTTPException(404,"Timeline event not found in this private FIR.")
        _police_fir_audit(conn,user["id"],record_id,"timeline_event_confirmed")
    return {"ok":True,"verification_status":"user_confirmed"}


@app.delete("/api/police-fir/records/{record_id}/timeline/{event_id}")
def delete_police_fir_timeline_event(record_id: str, event_id: str, request: Request):
    user = _require_privacy_consent(request,"police_fir_storage")
    with _account_db() as conn:
        _police_fir_tables(conn)
        _police_fir_document_schema(conn)
        _police_fir_legal_hold_schema(conn)
        conn.execute("BEGIN IMMEDIATE")
        _owned_police_fir_record(conn,user["id"],record_id)
        _ensure_police_fir_not_on_legal_hold(conn,user["id"],record_id)
        cursor = conn.execute("""UPDATE police_fir_timeline_events SET deleted_at=?
            WHERE id=? AND record_id=? AND user_id=? AND deleted_at IS NULL""",
            (datetime.now(timezone.utc).isoformat(),event_id,record_id,user["id"]))
        if cursor.rowcount!=1: raise HTTPException(404,"Timeline event not found in this private FIR.")
        _police_fir_audit(conn,user["id"],record_id,"timeline_event_deleted")
    return {"ok":True,"message":"Timeline event removed."}


@app.get("/api/police-fir/records/{record_id}/checklist")
def get_police_fir_document_checklist(record_id: str, request: Request):
    user = _require_privacy_consent(request,"police_fir_storage")
    with _account_db() as conn:
        _police_fir_tables(conn)
        _police_fir_document_schema(conn)
        _owned_police_fir_record(conn,user["id"],record_id)
        rows = conn.execute("""SELECT c.id,c.document_type,c.status,c.source_document_id,c.notes,
            c.created_at,c.updated_at,d.filename AS source_filename
            FROM police_fir_document_checklist c LEFT JOIN police_fir_documents d
            ON d.id=c.source_document_id AND d.user_id=c.user_id AND d.status='active'
            WHERE c.user_id=? AND c.record_id=? AND c.deleted_at IS NULL
            ORDER BY c.created_at ASC LIMIT 200""",(user["id"],record_id)).fetchall()
    return {"record_id":record_id,"items":[dict(row) for row in rows],
            "notice":"Checklist entries are user-managed reminders, not legal requirements. Applicability depends on case type, procedural stage, court directions and advocate review."}


def _validate_police_fir_checklist_source(conn,user_id,record_id,source_document_id):
    if source_document_id:
        source = conn.execute("""SELECT id FROM police_fir_documents WHERE id=? AND
            record_id=? AND user_id=? AND status='active'""",
            (source_document_id,record_id,user_id)).fetchone()
        if not source:
            raise HTTPException(404,"Source attachment not found in this private FIR.")


def _validate_police_fir_checklist_status(status):
    allowed = {"required","received","missing","not_applicable"}
    if status not in allowed:
        raise HTTPException(422,"Status must be required, received, missing or not_applicable.")


@app.post("/api/police-fir/records/{record_id}/checklist")
def add_police_fir_document_checklist_item(record_id: str, body: PoliceFIRDocumentChecklistItem, request: Request):
    user = _require_privacy_consent(request,"police_fir_storage")
    _validate_police_fir_checklist_status(body.status)
    now = datetime.now(timezone.utc).isoformat()
    item_id = secrets.token_urlsafe(18)
    with _account_db() as conn:
        _lock_police_fir_for_write(conn,user["id"],record_id)
        _validate_police_fir_checklist_source(conn,user["id"],record_id,body.source_document_id)
        conn.execute("""INSERT INTO police_fir_document_checklist
            (id,user_id,record_id,document_type,status,source_document_id,notes,created_at,updated_at)
            VALUES(?,?,?,?,?,?,?,?,?)""",
            (item_id,user["id"],record_id,body.document_type.strip(),body.status,
             body.source_document_id,body.notes.strip(),now,now))
        _police_fir_audit(conn,user["id"],record_id,"document_checklist_item_added")
    return {"ok":True,"item_id":item_id,"message":"Checklist item saved."}


@app.put("/api/police-fir/records/{record_id}/checklist/{item_id}")
def update_police_fir_document_checklist_item(record_id: str, item_id: str, body: PoliceFIRDocumentChecklistItem, request: Request):
    user = _require_privacy_consent(request,"police_fir_storage")
    _validate_police_fir_checklist_status(body.status)
    now = datetime.now(timezone.utc).isoformat()
    with _account_db() as conn:
        _lock_police_fir_for_write(conn,user["id"],record_id)
        _validate_police_fir_checklist_source(conn,user["id"],record_id,body.source_document_id)
        cursor = conn.execute("""UPDATE police_fir_document_checklist SET document_type=?,status=?,
            source_document_id=?,notes=?,updated_at=? WHERE id=? AND record_id=? AND user_id=? AND deleted_at IS NULL""",
            (body.document_type.strip(),body.status,body.source_document_id,body.notes.strip(),
             now,item_id,record_id,user["id"]))
        if cursor.rowcount != 1:
            raise HTTPException(404,"Checklist item not found in this private FIR.")
        _police_fir_audit(conn,user["id"],record_id,"document_checklist_item_updated")
    return {"ok":True,"message":"Checklist item updated."}


@app.delete("/api/police-fir/records/{record_id}/checklist/{item_id}")
def delete_police_fir_document_checklist_item(record_id: str, item_id: str, request: Request):
    user = _require_privacy_consent(request,"police_fir_storage")
    now = datetime.now(timezone.utc).isoformat()
    with _account_db() as conn:
        _police_fir_tables(conn)
        _police_fir_document_schema(conn)
        _police_fir_legal_hold_schema(conn)
        conn.execute("BEGIN IMMEDIATE")
        _owned_police_fir_record(conn,user["id"],record_id)
        _ensure_police_fir_not_on_legal_hold(conn,user["id"],record_id)
        cursor = conn.execute("""UPDATE police_fir_document_checklist SET deleted_at=?,updated_at=?
            WHERE id=? AND record_id=? AND user_id=? AND deleted_at IS NULL""",
            (now,now,item_id,record_id,user["id"]))
        if cursor.rowcount != 1:
            raise HTTPException(404,"Checklist item not found in this private FIR.")
        _police_fir_audit(conn,user["id"],record_id,"document_checklist_item_deleted")
    return {"ok":True,"message":"Checklist item removed."}


@app.delete("/api/police-fir/records/{record_id}/documents/{document_id}")
def delete_police_fir_document(record_id: str, document_id: str, request: Request):
    user = _require_privacy_consent(request,"police_fir_storage")
    now = datetime.now(timezone.utc).isoformat()
    with _account_db() as conn:
        _police_fir_document_schema(conn)
        _police_fir_legal_hold_schema(conn)
        conn.execute("BEGIN IMMEDIATE")
        _owned_police_fir_record(conn,user["id"],record_id)
        _ensure_police_fir_not_on_legal_hold(conn,user["id"],record_id)
        row = conn.execute("""SELECT id FROM police_fir_documents
          WHERE id=? AND record_id=? AND user_id=? AND status='active'""",
          (document_id,record_id,user["id"])).fetchone()
        if not row:
            raise HTTPException(404,"FIR attachment not found.")
        conn.execute("UPDATE police_fir_documents SET status='deleted',deleted_at=? WHERE id=? AND user_id=?",
                     (now,document_id,user["id"]))
        conn.execute("""INSERT INTO police_fir_document_audit
          (document_id,user_id,record_id,action,created_at) VALUES(?,?,?,?,?)""",
          (document_id,user["id"],record_id,"deleted",now))
    return {"ok":True,"message":"Attachment removed from your private FIR record."}


@app.get("/api/system/storage-health")
def storage_health():
    """Report whether account storage is on Railway's persistent mount without exposing paths or data."""
    db_path = _ACCOUNT_DB.resolve()
    persistent_root = _PERSISTENT_DATA_DIR.resolve()
    try:
        db_path.relative_to(persistent_root)
        on_persistent_volume = True
    except ValueError:
        on_persistent_volume = False
    parent = db_path.parent
    return {
        "ok": bool(on_persistent_volume and parent.exists() and os.access(parent, os.W_OK)),
        "database_configured": bool(os.getenv("BHARATLEGAL_DB_PATH", "").strip()),
        "database_on_persistent_volume": on_persistent_volume,
        "database_file_exists": db_path.is_file(),
        "database_directory_exists": parent.is_dir(),
        "database_directory_writable": bool(parent.is_dir() and os.access(parent, os.W_OK)),
        "persistent_mount": "/app/data",
    }
_SESSION_COOKIE = "bharatlegal_session"
_SESSION_TTL = 60 * 60 * 24 * 14
_PASSWORD_ITERATIONS = 310_000

@contextmanager
def _account_db():
    _ACCOUNT_DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(_ACCOUNT_DB), timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")
    try:
        conn.executescript("""
          CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY, email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL, password_salt TEXT NOT NULL,
            created_at TEXT NOT NULL
          );
          CREATE TABLE IF NOT EXISTS sessions (
            token_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            expires_at INTEGER NOT NULL, created_at TEXT NOT NULL
          );
          CREATE TABLE IF NOT EXISTS matters (
            id TEXT NOT NULL, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            payload TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
            PRIMARY KEY(user_id, id)
          );
        """)
        session_columns = {row["name"] for row in conn.execute("PRAGMA table_info(sessions)").fetchall()}
        if "mfa_verified_until" not in session_columns:
            conn.execute("ALTER TABLE sessions ADD COLUMN mfa_verified_until INTEGER")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
def _password_digest(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _PASSWORD_ITERATIONS).hex()


# Run the same PBKDF2 work for unknown accounts so login failures do not expose
# account existence through a cheap, distinguishable response path.
_DUMMY_PASSWORD_SALT = b"bharatlegal-login-dummy-salt-v1"
_DUMMY_PASSWORD_HASH = _password_digest("not-a-real-user-password", _DUMMY_PASSWORD_SALT)


def _verify_password(password: str, stored_hash: str | None, stored_salt_hex: str | None) -> bool:
    try:
        if not stored_hash or not stored_salt_hex:
            raise ValueError("Missing password verifier")
        salt = bytes.fromhex(stored_salt_hex)
        if len(salt) < 16:
            raise ValueError("Invalid password salt")
        candidate = _password_digest(password, salt)
        return hmac.compare_digest(candidate, stored_hash)
    except (TypeError, ValueError):
        candidate = _password_digest(password, _DUMMY_PASSWORD_SALT)
        hmac.compare_digest(candidate, _DUMMY_PASSWORD_HASH)
        return False


def _session_secret() -> bytes:
    value = os.getenv("BHARATLEGAL_SESSION_SECRET", "")
    if len(value) < 32:
        raise HTTPException(503, "Account service is not configured. Contact the BharatLegal administrator.")
    return value.encode("utf-8")

def _new_session(user_id: str, response):
    token = secrets.token_urlsafe(48)
    now = int(time.time())
    with _account_db() as conn:
        conn.execute("INSERT INTO sessions(token_hash,user_id,expires_at,created_at) VALUES(?,?,?,?)",
                     (hashlib.sha256(token.encode()).hexdigest(), user_id, now + _SESSION_TTL,
                      datetime.now(timezone.utc).isoformat()))
    response.set_cookie(_SESSION_COOKIE, token, max_age=_SESSION_TTL, httponly=True,
                        secure=True, samesite="lax", path="/")


def _rotate_staff_mfa_session(conn, old_token: str, user_id: str, response, *, now: int | None = None) -> bool:
    """Replace the pre-step-up bearer token with a fresh, session-bound MFA session."""
    current = int(time.time() if now is None else now)
    if not conn.in_transaction:
        conn.execute("BEGIN IMMEDIATE")
    old_digest = hashlib.sha256(old_token.encode()).hexdigest()
    row = conn.execute(
        "SELECT expires_at FROM sessions WHERE token_hash=? AND user_id=? AND expires_at>?",
        (old_digest, user_id, current),
    ).fetchone()
    if not row:
        return False
    expires_at = int(row["expires_at"])
    new_token = secrets.token_urlsafe(48)
    new_digest = hashlib.sha256(new_token.encode()).hexdigest()
    verified_until = min(current + 600, expires_at)
    conn.execute(
        "INSERT INTO sessions(token_hash,user_id,expires_at,created_at,mfa_verified_until) VALUES(?,?,?,?,?)",
        (new_digest, user_id, expires_at, datetime.now(timezone.utc).isoformat(), verified_until),
    )
    revoked = conn.execute(
        "DELETE FROM sessions WHERE token_hash=? AND user_id=?",
        (old_digest, user_id),
    ).rowcount
    if revoked != 1:
        raise RuntimeError("Could not atomically rotate the staff MFA session.")
    response.set_cookie(
        _SESSION_COOKIE,
        new_token,
        max_age=max(1, expires_at - current),
        httponly=True,
        secure=True,
        samesite="lax",
        path="/",
    )
    return True
    
def _current_user(request: Request):
    token = request.cookies.get(_SESSION_COOKIE)
    if not token or len(token) > 200:
        raise HTTPException(401, "Please sign in to continue.")
    digest = hashlib.sha256(token.encode()).hexdigest()
    with _account_db() as conn:
        row = conn.execute("SELECT u.id,u.email FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token_hash=? AND s.expires_at>?",
                           (digest, int(time.time()))).fetchone()
    if not row:
        raise HTTPException(401, "Your session has expired. Please sign in again.")
    return {"id": row["id"], "email": row["email"]}

def _configured_account_role(email: str) -> str:
    """Resolve staff roles only from server-side deployment allowlists; never from client input."""
    normalized = email.strip().lower()
    admins = {x.strip().lower() for x in os.getenv("BHARATLEGAL_ADMIN_EMAILS", "").split(",") if x.strip()}
    reviewers = {x.strip().lower() for x in os.getenv("BHARATLEGAL_ADVOCATE_REVIEWER_EMAILS", "").split(",") if x.strip()}
    if normalized in admins:
        return "admin"
    if normalized in reviewers:
        return "advocate_reviewer"
    return "user"

def _staff_mfa_encryption_key() -> str:
    key = os.getenv("BHARATLEGAL_STAFF_MFA_ENCRYPTION_KEY", "").strip()
    if not key:
        raise HTTPException(503, "Staff MFA is not configured. Contact the BharatLegal administrator.")
    try:
        Fernet(key.encode("ascii"))
    except (ValueError, UnicodeEncodeError):
        raise HTTPException(503, "Staff MFA encryption configuration is invalid. Contact the BharatLegal administrator.")
    return key


def _staff_reauthentication(user_id: str, password: str):
    with _account_db() as conn:
        row = conn.execute(
            "SELECT password_hash,password_salt FROM users WHERE id=?", (user_id,)
        ).fetchone()
    if not row or not _verify_password(password, row["password_hash"], row["password_salt"]):
        raise HTTPException(401, "Password confirmation failed.")


def _require_staff(request: Request, allowed_roles=("admin", "advocate_reviewer")):
    user = _current_user(request)
    role = _configured_account_role(user["email"])
    if role not in allowed_roles:
        raise HTTPException(403, "This workspace is restricted to authorised BharatLegal operations staff.")
    key = _staff_mfa_encryption_key()
    token = request.cookies.get(_SESSION_COOKIE, "")
    with _account_db() as conn:
        ensure_staff_mfa_schema(conn)
        status = mfa_status(conn, user["id"])
        if not status["enabled"]:
            raise HTTPException(403, "Staff MFA enrollment is required before accessing this workspace.")
        secret_row = conn.execute(
            "SELECT encrypted_secret FROM staff_mfa WHERE user_id=? AND status='enabled'",
            (user["id"],),
        ).fetchone()
        try:
            decrypt_totp_secret(bytes(secret_row["encrypted_secret"]), key)
        except (ValueError, TypeError):
            raise HTTPException(503, "Staff MFA key cannot decrypt the enrolled authenticator secret. Contact the administrator.")
        if not session_has_recent_mfa(conn, token):
            raise HTTPException(403, {
                "code": "STAFF_MFA_STEP_UP_REQUIRED",
                "message": "Complete staff MFA verification to access this workspace.",
                "verify_url": "/api/account/staff-mfa/verify",
            })
    return {**user, "role": role}


class StaffMfaPassword(BaseModel):
    password: str = Field(min_length=12, max_length=256)


class StaffMfaCode(BaseModel):
    code: str = Field(min_length=6, max_length=20)


class StaffMfaEnrollmentConfirmation(BaseModel):
    password: str = Field(min_length=12, max_length=256)
    code: str = Field(min_length=6, max_length=6)


@app.post("/api/account/staff-mfa/enroll")
def staff_mfa_enroll(body: StaffMfaPassword, request: Request, response: Response):
    user = _current_user(request)
    if _configured_account_role(user["email"]) == "user":
        raise HTTPException(403, "Staff MFA enrollment is restricted to authorised operations staff.")
    key = _staff_mfa_encryption_key()
    _account_rate_limit(_account_attempt_key(request, user["email"] + ":staff-mfa-enroll"), limit=5, ip_key=_account_ip_attempt_key(request), ip_limit=30)
    _staff_reauthentication(user["id"], body.password)
    secret = new_totp_secret()
    try:
        with _account_db() as conn:
            ensure_staff_mfa_schema(conn)
            store_pending_enrollment(conn, user["id"], secret, key, ttl_seconds=600)
    except ValueError as exc:
        raise HTTPException(409, str(exc))
    response.headers["Cache-Control"] = "no-store, max-age=0"
    response.headers["Pragma"] = "no-cache"
    return {
        "ok": True,
        "status": "pending_confirmation",
        "secret": secret,
        "provisioning_uri": provisioning_uri(secret, user["email"]),
        "expires_in_seconds": 600,
        "notice": "Add this account to an authenticator app. The secret is shown once; confirm with the current six-digit code.",
    }


@app.post("/api/account/staff-mfa/enroll/confirm")
def staff_mfa_enroll_confirm(body: StaffMfaEnrollmentConfirmation, request: Request, response: Response):
    user = _current_user(request)
    if _configured_account_role(user["email"]) == "user":
        raise HTTPException(403, "Staff MFA enrollment is restricted to authorised operations staff.")
    key = _staff_mfa_encryption_key()
    _account_rate_limit(
        _account_attempt_key(request, user["email"] + ":staff-mfa-enroll-confirm"),
        limit=10,
        ip_key=_account_ip_attempt_key(request),
        ip_limit=30,
    )
    _staff_reauthentication(user["id"], body.password)
    codes = generate_recovery_codes()
    token = request.cookies.get(_SESSION_COOKIE, "")
    with _account_db() as conn:
        ensure_staff_mfa_schema(conn)
        confirmed = confirm_enrollment(conn, user["id"], body.code, key)
        if confirmed:
            replace_recovery_codes(conn, user["id"], codes)
            session_marked = _rotate_staff_mfa_session(conn, token, user["id"], response)
        else:
            session_marked = False
    if not confirmed:
        raise HTTPException(400, "MFA confirmation failed. Check the current code or restart enrollment.")
    if not session_marked:
        raise HTTPException(401, "Your session expired. Sign in again.")
    response.headers["Cache-Control"] = "no-store, max-age=0"
    response.headers["Pragma"] = "no-cache"
    return {
        "ok": True,
        "enabled": True,
        "step_up_expires_in_seconds": 600,
        "recovery_codes": codes,
        "recovery_notice": "Save these recovery codes securely. They are shown only once.",
    }


@app.post("/api/account/staff-mfa/verify")
def staff_mfa_verify(body: StaffMfaCode, request: Request, response: Response):
    user = _current_user(request)
    if _configured_account_role(user["email"]) == "user":
        raise HTTPException(403, "Staff MFA verification is restricted to authorised operations staff.")
    key = _staff_mfa_encryption_key()
    _account_rate_limit(_account_attempt_key(request, user["email"] + ":staff-mfa"), limit=10, ip_key=_account_ip_attempt_key(request), ip_limit=60)
    token = request.cookies.get(_SESSION_COOKIE, "")
    with _account_db() as conn:
        ensure_staff_mfa_schema(conn)
        status = mfa_status(conn, user["id"])
        if not status["enabled"]:
            raise HTTPException(403, "Complete staff MFA enrollment before verification.")
        if len(body.code) == 6 and body.code.isdigit():
            accepted = accept_totp_counter(conn, user["id"], body.code, key)
        else:
            accepted = consume_recovery_code(conn, user["id"], body.code)
        if accepted:
            session_marked = _rotate_staff_mfa_session(conn, token, user["id"], response)
        else:
            session_marked = False
    if not accepted:
        raise HTTPException(401, "Staff MFA code is invalid, expired, already used or temporarily locked.")
    if not session_marked:
        raise HTTPException(401, "Your session expired. Sign in again.")
    response.headers["Cache-Control"] = "no-store, max-age=0"
    response.headers["Pragma"] = "no-cache"
    return {"ok": True, "verified": True, "step_up_expires_in_seconds": 600}


@app.post("/api/account/staff-mfa/recovery-codes")
def staff_mfa_regenerate_recovery_codes(body: StaffMfaCode, request: Request, response: Response):
    staff = _require_staff(request)
    key = _staff_mfa_encryption_key()
    _account_rate_limit(_account_attempt_key(request, staff["email"] + ":staff-mfa-recovery"), limit=5, ip_key=_account_ip_attempt_key(request), ip_limit=30)
    with _account_db() as conn:
        ensure_staff_mfa_schema(conn)
        accepted = accept_totp_counter(conn, staff["id"], body.code, key)
        if accepted:
            codes = generate_recovery_codes()
            replace_recovery_codes(conn, staff["id"], codes)
    if not accepted:
        raise HTTPException(401, "A fresh authenticator code is required.")
    response.headers["Cache-Control"] = "no-store, max-age=0"
    response.headers["Pragma"] = "no-cache"
    return {"ok": True, "recovery_codes": codes, "notice": "Previous recovery codes are invalid. Save these new codes securely."}

class AccountCredentials(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=12, max_length=256)

class MatterPayload(BaseModel):
    id: str = Field(min_length=1, max_length=100)
    data: dict

# Database-backed throttling is shared across app workers. Each login/register
# request consumes both an IP+account bucket and (when supplied) an IP-wide bucket,
# preventing a caller from bypassing limits by cycling through email addresses.
def _account_rate_limit(
    key: str,
    limit: int = 10,
    window_seconds: int = 900,
    ip_key: str | None = None,
    ip_limit: int | None = None,
):
    now = int(time.time())
    scopes = [(key, limit)]
    if ip_key:
        scopes.append((ip_key, ip_limit if ip_limit is not None else max(limit, 60)))
    with _account_db() as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS auth_attempts (key TEXT NOT NULL, attempted_at INTEGER NOT NULL)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_auth_attempts_key_time ON auth_attempts(key, attempted_at)"
        )
        # Acquire the SQLite write reservation before counting so concurrent workers
        # cannot all pass the same remaining slot.
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("DELETE FROM auth_attempts WHERE attempted_at < ?", (now - window_seconds,))
        for scope_key, scope_limit in scopes:
            count = conn.execute(
                "SELECT COUNT(*) FROM auth_attempts WHERE key=? AND attempted_at>?",
                (scope_key, now - window_seconds),
            ).fetchone()[0]
            if count >= scope_limit:
                raise HTTPException(
                    429, "Too many account attempts. Please wait 15 minutes and try again."
                )
        conn.executemany(
            "INSERT INTO auth_attempts(key,attempted_at) VALUES(?,?)",
            [(scope_key, now) for scope_key, _ in scopes],
        )


def _account_client_ip(request: Request) -> str:
    """Resolve the rate-limit IP without trusting arbitrary forwarding headers.

    Railway's public HTTP edge overwrites X-Real-IP. Trust it only after an
    operator explicitly confirms that this service is reachable only through
    that edge and trusted workloads in the same environment.
    """
    socket_ip = request.client.host if request.client else "unknown"
    if os.getenv("BHARATLEGAL_TRUST_RAILWAY_X_REAL_IP", "").strip().lower() != "true":
        return socket_ip
    values = request.headers.getlist("x-real-ip")
    if len(values) != 1:
        return socket_ip
    try:
        return str(ipaddress.ip_address(values[0].strip()))
    except ValueError:
        return socket_ip


def _account_attempt_key(request: Request, email: str) -> str:
    ip = _account_client_ip(request)
    return hashlib.sha256((ip + "|" + email.strip().lower()).encode()).hexdigest()


def _account_ip_attempt_key(request: Request) -> str:
    ip = _account_client_ip(request)
    return hashlib.sha256(("account-ip|" + ip).encode()).hexdigest()

def _public_registration_enabled() -> bool:
    """Keep unverified public sign-ups closed until email verification is implemented."""
    return os.getenv("BHARATLEGAL_ALLOW_UNVERIFIED_SIGNUPS", "false").strip().lower() == "true"

@app.post("/api/account/register")
def account_register(body: AccountCredentials, request: Request, response: Response):
    if not _public_registration_enabled():
        raise HTTPException(503, "New account registration is temporarily closed until email verification is available. Existing accounts can still sign in.")
    email = body.email.strip().lower()
    _account_rate_limit(_account_attempt_key(request, email), limit=5, ip_key=_account_ip_attempt_key(request), ip_limit=15)
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        raise HTTPException(422, "Enter a valid email address.")
    if len(body.password) < 12 or not re.search(r"[A-Za-z]", body.password) or not re.search(r"\d", body.password):
        raise HTTPException(422, "Use at least 12 characters, including a letter and a number.")
    _session_secret()
    user_id, salt = secrets.token_urlsafe(18), secrets.token_bytes(16)
    digest = _password_digest(body.password, salt)
    try:
        with _account_db() as conn:
            conn.execute("INSERT INTO users(id,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                         (user_id, email, digest, salt.hex(), datetime.now(timezone.utc).isoformat()))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "An account with this email already exists.")
    _new_session(user_id, response)
    return {"user": {"id": user_id, "email": email}, "message": "Account created. Add an email-verification workflow before enabling public production sign-ups."}

@app.post("/api/account/login")
def account_login(body: AccountCredentials, request: Request, response: Response):
    email = body.email.strip().lower()
    _account_rate_limit(_account_attempt_key(request, email), limit=10, ip_key=_account_ip_attempt_key(request), ip_limit=60)
    with _account_db() as conn:
        row = conn.execute("SELECT id,email,password_hash,password_salt FROM users WHERE email=?", (email,)).fetchone()
    if row:
        valid_password = _verify_password(body.password, row["password_hash"], row["password_salt"])
    else:
        _verify_password(body.password, _DUMMY_PASSWORD_HASH, _DUMMY_PASSWORD_SALT.hex())
        valid_password = False
    if not valid_password:
        raise HTTPException(401, "Email or password is incorrect.")
    _session_secret()
    _new_session(row["id"], response)
    return {"user": {"id": row["id"], "email": row["email"]}}

@app.get("/api/account/me")
def account_me(request: Request):
    user = _current_user(request)
    return {"user": {**user, "role": _configured_account_role(user["email"])}}

@app.get("/api/advocate/verification/staff")
def advocate_verification_staff_workspace(request: Request):
    staff = _require_staff(request)
    return {
        "ok": True,
        "role": staff["role"],
        "workspace": "advocate_verification",
        "records_enabled": False,
        "message": "Authorised staff access confirmed. Real advocate records remain disabled until secure storage, audit logging and approved verification procedures are deployed."
    }

@app.get("/api/advocate/verification/access")
def advocate_verification_access(request: Request):
    """Expose the signed-in user's server-resolved staff access; no applicant data is returned."""
    user = _current_user(request)
    role = _configured_account_role(user["email"])
    return {
        "authenticated": True,
        "authorised": role in ("admin", "advocate_reviewer"),
        "role": role,
        "operational_records_enabled": False,
        "message": "Staff role is resolved from server-side deployment configuration. Applicant records remain disabled until secure storage, audit logging and approved verification procedures are implemented."
    }

@app.post("/api/account/logout")
def account_logout(request: Request, response: Response):
    token = request.cookies.get(_SESSION_COOKIE)
    if token:
        with _account_db() as conn:
            conn.execute("DELETE FROM sessions WHERE token_hash=?", (hashlib.sha256(token.encode()).hexdigest(),))
    response.delete_cookie(_SESSION_COOKIE, path="/", secure=True, httponly=True, samesite="lax")
    return {"ok": True}

@app.post("/api/account/sessions/revoke-all")
def account_revoke_all_sessions(request: Request, response: Response):
    """Revoke every active session for the authenticated account, including this one."""
    user = _current_user(request)
    with _account_db() as conn:
        revoked = conn.execute("DELETE FROM sessions WHERE user_id=?", (user["id"],)).rowcount
    response.delete_cookie(_SESSION_COOKIE, path="/", secure=True, httponly=True, samesite="lax")
    return {"ok": True, "revoked_sessions": revoked}


# Privacy and data-rights foundation. This is an operational workflow, not a legal-compliance certification.
_PRIVACY_NOTICE_VERSION = "2026-11-30-v1"
_PRIVACY_PURPOSES = {
    "account_service": {"label": "Account and security", "required": True, "description": "Sign-in, session security and account administration."},
    "cloud_matter_storage": {"label": "Cloud matter storage", "required": False, "description": "Synchronise matters and saved cases to your account."},
    "ai_processing": {"label": "AI-assisted processing", "required": False, "description": "Process prompts and documents with the configured AI provider to generate requested outputs."},
    "police_fir_storage": {"label": "Private FIR workspace storage", "required": False, "description": "Store and search FIR references and limited case particulars in your private account workspace. Do not store protected identities or records you are not authorised to handle."},
    "third_party_court_data": {"label": "Third-party court-data lookup", "required": False, "description": "Send search parameters to the configured independent court-data provider when you request a lookup."},
    "optional_translation": {"label": "Optional translation services", "required": False, "description": "Use configured translation services, including Bhashini if enabled, when you request translation."},
}

class PrivacyConsentUpdate(BaseModel):
    purpose: str = Field(min_length=3, max_length=64)
    granted: bool

class PrivacyRequestCreate(BaseModel):
    request_type: str = Field(min_length=5, max_length=24)
    message: str = Field(default="", max_length=2000)

def _privacy_tables(conn):
    conn.executescript("""
      CREATE TABLE IF NOT EXISTS privacy_consents (
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        purpose TEXT NOT NULL, notice_version TEXT NOT NULL,
        granted INTEGER NOT NULL CHECK(granted IN (0,1)),
        updated_at TEXT NOT NULL,
        PRIMARY KEY(user_id, purpose)
      );
      CREATE TABLE IF NOT EXISTS privacy_requests (
        id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        request_type TEXT NOT NULL, message TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'received',
        created_at TEXT NOT NULL, updated_at TEXT NOT NULL
      );
      CREATE INDEX IF NOT EXISTS idx_privacy_requests_user ON privacy_requests(user_id, created_at);
    """)

def _require_privacy_consent(request: Request, purpose: str = "ai_processing"):
    """Fail closed before sending user content to an external processing purpose."""
    user = _current_user(request)
    if purpose not in _PRIVACY_PURPOSES:
        raise HTTPException(500, "Privacy purpose is not configured.")
    with _account_db() as conn:
        _privacy_tables(conn)
        row = conn.execute(
            "SELECT granted, notice_version FROM privacy_consents WHERE user_id=? AND purpose=?",
            (user["id"], purpose),
        ).fetchone()
    if not row or not bool(row["granted"]):
        raise HTTPException(
            403,
            {
                "code": "PRIVACY_CONSENT_REQUIRED",
                "purpose": purpose,
                "message": "Please sign in and enable this processing purpose in Privacy & Data Rights before using this feature.",
                "privacy_url": "/privacy",
            },
        )
    if row["notice_version"] != _PRIVACY_NOTICE_VERSION:
        raise HTTPException(
            403,
            {
                "code": "PRIVACY_NOTICE_REVIEW_REQUIRED",
                "purpose": purpose,
                "message": "The privacy notice has changed. Review it and save your preference again before using this feature.",
                "privacy_url": "/privacy",
            },
        )
    return user


@app.middleware("http")
async def privacy_provider_consent_gate(request: Request, call_next):
    """Enforce purpose preferences at cloud-storage and third-party service boundaries."""
    path = request.url.path
    method = request.method.upper()
    required_purposes = []
    if path == "/api/matters" or path.startswith("/api/matters/") or path == "/api/saved-cases" or path.startswith("/api/saved-cases/"):
        if method in {"GET", "PUT", "POST", "DELETE"}:
            required_purposes.append("cloud_matter_storage")
    if path.startswith("/api/police-fir/records") and method in {"GET", "POST", "DELETE"}:
        required_purposes.append("police_fir_storage")
    if path.startswith("/api/bhashini/") and path not in {"/api/bhashini/status"} and method == "POST":
        required_purposes.append("optional_translation")
    court_status_routes = {
        "/api/courts/structure/status", "/api/courts/provider-health",
        "/api/courts/data-status", "/api/courts/search-capabilities",
    }
    if path.startswith("/api/courts/") and path not in court_status_routes:
        required_purposes.append("third_party_court_data")
    if path.startswith("/api/courts/") and "/order-ai/" in path:
        required_purposes.append("ai_processing")
    for purpose in required_purposes:
        try:
            _require_privacy_consent(request, purpose)
        except HTTPException as exc:
            return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
    return await call_next(request)


@app.get("/api/privacy/notice")
def privacy_notice():
    return {
        "version": _PRIVACY_NOTICE_VERSION,
        "last_updated": "2026-11-30",
        "controller": "BharatLegal AI service operator",
        "contact": os.getenv("BHARATLEGAL_PRIVACY_CONTACT", ""),
        "purposes": [
            {"code": code, **details}
            for code, details in _PRIVACY_PURPOSES.items()
        ],
        "data_categories": [
            "Account identifiers and authentication/session records",
            "Matter and saved-case content that you choose to store",
            "Prompts, uploaded material and generated outputs when you use AI features",
            "Technical and security information needed to operate and protect the service",
        ],
        "service_providers": [
            {"name": "Railway", "purpose": "Application hosting and persistent database storage"},
            {"name": "Configured AI provider", "purpose": "AI processing when a generation feature is used"},
            {"name": "eCourtsIndia partner service", "purpose": "Independent third-party court-data lookups when requested"},
            {"name": "Bhashini", "purpose": "Optional translation processing only when configured and used"},
        ],
        "rights_and_choices": [
            "View your account privacy settings and recorded purpose preferences",
            "Withdraw an optional purpose preference for future processing",
            "Submit access, correction, erasure or grievance requests",
        ],
        "important_limits": [
            "Do not upload personal or confidential client information unless you are authorised to do so.",
            "Some records may need to be retained for security, legal, contractual or dispute-resolution reasons.",
            "Submitting an erasure request does not immediately delete legal matter records or backups; requests are reviewed for applicable retention duties and legal holds.",
            "The privacy notice is a product disclosure baseline and must be completed with the operator's legal identity, retention periods, vendor contracts and counsel review before public launch.",
        ],
    }

@app.get("/api/privacy/export")
def privacy_export(request: Request):
    """Provide an authenticated, account-scoped copy of stored account and matter data."""
    user = _current_user(request)
    with _account_db() as conn:
        _privacy_tables(conn)
        account = conn.execute("SELECT email,created_at FROM users WHERE id=?", (user["id"],)).fetchone()
        matters = conn.execute("SELECT id,payload,created_at,updated_at FROM matters WHERE user_id=? ORDER BY updated_at DESC", (user["id"],)).fetchall()
        consents = conn.execute("SELECT purpose,notice_version,granted,updated_at FROM privacy_consents WHERE user_id=? ORDER BY purpose", (user["id"],)).fetchall()
        requests = conn.execute("SELECT id,request_type,message,status,created_at,updated_at FROM privacy_requests WHERE user_id=? ORDER BY created_at DESC", (user["id"],)).fetchall()
    return {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "notice_version": _PRIVACY_NOTICE_VERSION,
        "account": dict(account) if account else {"email": user["email"]},
        "stored_matters": [
            {"id": row["id"], "data": json.loads(row["payload"]), "created_at": row["created_at"], "updated_at": row["updated_at"]}
            for row in matters
        ],
        "privacy_preferences": [
            {"purpose": row["purpose"], "notice_version": row["notice_version"], "granted": bool(row["granted"]), "updated_at": row["updated_at"]}
            for row in consents
        ],
        "privacy_requests": [dict(row) for row in requests],
        "scope_note": (
            "This is a limited account export, not a complete account archive. It currently includes account details, owned cloud matters, privacy preferences and privacy requests. "
            "It does not currently include matter-share grants or audit history, encrypted matter documents, private FIR records or their attachments/briefs/timelines/checklists, advocate application data or review audit, staff authentication/security records, or court-data records held in the separate court database. It does not include provider-side copies, transient server logs, backups or data held independently by third parties. "
            "Security secrets, session credentials, MFA secrets and recovery-code digests are never included. Contact the privacy team to request review of omitted categories."
        ),
    }


@app.get("/api/privacy/dashboard")
def privacy_dashboard(request: Request):
    user = _current_user(request)
    with _account_db() as conn:
        _privacy_tables(conn)
        rows = conn.execute("SELECT purpose,granted,notice_version,updated_at FROM privacy_consents WHERE user_id=?",
                            (user["id"],)).fetchall()
        counts = conn.execute("SELECT COUNT(*) AS matter_count, MAX(updated_at) AS last_matter_update FROM matters WHERE user_id=?",
                              (user["id"],)).fetchone()
        requests = conn.execute("SELECT id,request_type,status,created_at,updated_at FROM privacy_requests WHERE user_id=? ORDER BY created_at DESC LIMIT 50",
                                (user["id"],)).fetchall()
    saved = {row["purpose"]: {"granted": bool(row["granted"]), "notice_version": row["notice_version"], "updated_at": row["updated_at"]} for row in rows}
    return {
        "user": {"email": user["email"]},
        "notice_version": _PRIVACY_NOTICE_VERSION,
        "purposes": [
            {"code": code, **details, "preference": saved.get(code)}
            for code, details in _PRIVACY_PURPOSES.items()
        ],
        "stored_matter_count": counts["matter_count"],
        "last_matter_update": counts["last_matter_update"],
        "requests": [dict(row) for row in requests],
    }

@app.put("/api/privacy/consents")
def privacy_update_consent(body: PrivacyConsentUpdate, request: Request):
    user = _current_user(request)
    purpose = _PRIVACY_PURPOSES.get(body.purpose)
    if not purpose:
        raise HTTPException(422, "Unknown privacy purpose.")
    if purpose["required"] and not body.granted:
        raise HTTPException(422, "This purpose is necessary to provide account security and cannot be disabled here.")
    now = datetime.now(timezone.utc).isoformat()
    with _account_db() as conn:
        _privacy_tables(conn)
        conn.execute("""INSERT INTO privacy_consents(user_id,purpose,notice_version,granted,updated_at)
          VALUES(?,?,?,?,?) ON CONFLICT(user_id,purpose) DO UPDATE SET
          notice_version=excluded.notice_version,granted=excluded.granted,updated_at=excluded.updated_at""",
          (user["id"], body.purpose, _PRIVACY_NOTICE_VERSION, int(body.granted), now))
    return {"ok": True, "purpose": body.purpose, "granted": body.granted, "notice_version": _PRIVACY_NOTICE_VERSION, "updated_at": now}

@app.post("/api/privacy/requests")
def privacy_create_request(body: PrivacyRequestCreate, request: Request):
    user = _current_user(request)
    allowed = {"access", "correction", "erasure", "grievance"}
    request_type = body.request_type.strip().lower()
    if request_type not in allowed:
        raise HTTPException(422, "Request type must be access, correction, erasure or grievance.")
    request_id = secrets.token_urlsafe(18)
    now = datetime.now(timezone.utc).isoformat()
    with _account_db() as conn:
        _privacy_tables(conn)
        conn.execute("""INSERT INTO privacy_requests(id,user_id,request_type,message,status,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?)""",
          (request_id, user["id"], request_type, body.message.strip(), "received", now, now))
    return {"ok": True, "request_id": request_id, "status": "received", "message": "Your request has been recorded. The operator must review it and respond; this endpoint does not itself complete access, correction or erasure."}


# Operator-only privacy request review. The admin secret is configured in Railway, never in source.
class PrivacyAdminUpdate(BaseModel):
    status: str = Field(min_length=3, max_length=24)
    resolution_note: str = Field(default="", max_length=4000)
    due_at: str = Field(default="", max_length=40)

def _privacy_admin_authorized(request: Request):
    configured = os.getenv("BHARATLEGAL_PRIVACY_ADMIN_TOKEN", "")
    supplied = request.headers.get("x-bharatlegal-admin-token", "")
    if len(configured) < 32 or not supplied or not hmac.compare_digest(configured, supplied):
        raise HTTPException(401, "Privacy administrator authentication required.")
    return os.getenv("BHARATLEGAL_PRIVACY_ADMIN_ID", "configured-privacy-operator")

def _privacy_admin_schema(conn):
    _privacy_tables(conn)
    columns = {row["name"] for row in conn.execute("PRAGMA table_info(privacy_requests)").fetchall()}
    if "reviewer" not in columns:
        conn.execute("ALTER TABLE privacy_requests ADD COLUMN reviewer TEXT")
    if "resolution_note" not in columns:
        conn.execute("ALTER TABLE privacy_requests ADD COLUMN resolution_note TEXT NOT NULL DEFAULT ''")
    if "due_at" not in columns:
        conn.execute("ALTER TABLE privacy_requests ADD COLUMN due_at TEXT")
    conn.executescript("""
      CREATE TABLE IF NOT EXISTS privacy_request_audit (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        request_id TEXT NOT NULL,
        actor TEXT NOT NULL,
        action TEXT NOT NULL,
        from_status TEXT,
        to_status TEXT,
        note TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL
      );
      CREATE INDEX IF NOT EXISTS idx_privacy_audit_request ON privacy_request_audit(request_id,id);
      CREATE TRIGGER IF NOT EXISTS privacy_audit_no_update
        BEFORE UPDATE ON privacy_request_audit BEGIN SELECT RAISE(ABORT,'privacy audit is append-only'); END;
      CREATE TRIGGER IF NOT EXISTS privacy_audit_no_delete
        BEFORE DELETE ON privacy_request_audit BEGIN SELECT RAISE(ABORT,'privacy audit is append-only'); END;
    """)

@app.get("/api/privacy/admin/requests")
def privacy_admin_list(request: Request, status: str = "", limit: int = 50, offset: int = 0):
    actor = _privacy_admin_authorized(request)
    if limit < 1 or limit > 100 or offset < 0 or offset > 100000:
        raise HTTPException(422, "Use limit 1–100 and offset 0–100000.")
    with _account_db() as conn:
        _privacy_admin_schema(conn)
        query = """SELECT r.id,r.user_id,u.email,r.request_type,r.message,r.status,r.created_at,
                          r.updated_at,r.reviewer,r.resolution_note,r.due_at
                   FROM privacy_requests r JOIN users u ON u.id=r.user_id"""
        params = []
        if status:
            if status not in {"received","verified","in_review","resolved","rejected"}:
                raise HTTPException(422, "Unknown request status.")
            query += " WHERE r.status=?"
            params.append(status)
        query += " ORDER BY r.created_at ASC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        rows = conn.execute(query, params).fetchall()
        total = conn.execute("SELECT COUNT(*) FROM privacy_requests" + (" WHERE status=?" if status else ""), ([status] if status else [])).fetchone()[0]
    return {"items":[dict(row) for row in rows],"total":total,"limit":limit,"offset":offset,"reviewer":actor}

@app.get("/api/privacy/admin/requests/{request_id}/audit")
def privacy_admin_audit(request_id: str, request: Request):
    _privacy_admin_authorized(request)
    with _account_db() as conn:
        _privacy_admin_schema(conn)
        exists = conn.execute("SELECT 1 FROM privacy_requests WHERE id=?", (request_id,)).fetchone()
        if not exists:
            raise HTTPException(404, "Privacy request not found.")
        rows = conn.execute("SELECT actor,action,from_status,to_status,note,created_at FROM privacy_request_audit WHERE request_id=? ORDER BY id", (request_id,)).fetchall()
    return {"request_id":request_id,"events":[dict(row) for row in rows]}

@app.patch("/api/privacy/admin/requests/{request_id}")
def privacy_admin_update(request_id: str, body: PrivacyAdminUpdate, request: Request):
    actor = _privacy_admin_authorized(request)
    allowed = {"received","verified","in_review","resolved","rejected"}
    transitions = {
        "received":{"verified","rejected"},
        "verified":{"in_review","rejected"},
        "in_review":{"resolved","rejected"},
        "resolved":set(),
        "rejected":set(),
    }
    target = body.status.strip().lower()
    if target not in allowed:
        raise HTTPException(422, "Unknown request status.")
    if target in {"resolved","rejected"} and len(body.resolution_note.strip()) < 10:
        raise HTTPException(422, "A resolution note of at least 10 characters is required.")
    due_at = body.due_at.strip()
    if due_at:
        try:
            datetime.fromisoformat(due_at.replace("Z","+00:00"))
        except ValueError:
            raise HTTPException(422, "due_at must be an ISO-8601 date/time.")
    now = datetime.now(timezone.utc).isoformat()
    with _account_db() as conn:
        _privacy_admin_schema(conn)
        row = conn.execute("SELECT status FROM privacy_requests WHERE id=?", (request_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Privacy request not found.")
        old = row["status"]
        if target not in transitions.get(old,set()):
            raise HTTPException(409, "Invalid status transition from " + old + " to " + target + ".")
        note = body.resolution_note.strip()
        conn.execute("""UPDATE privacy_requests SET status=?,updated_at=?,reviewer=?,
                        resolution_note=?,due_at=COALESCE(NULLIF(?,''),due_at) WHERE id=?""",
                     (target,now,actor,note,due_at,request_id))
        conn.execute("""INSERT INTO privacy_request_audit(request_id,actor,action,from_status,to_status,note,created_at)
                        VALUES(?,?,?,?,?,?,?)""",
                     (request_id,actor,"status_changed",old,target,note,now))
    return {"ok":True,"request_id":request_id,"from_status":old,"status":target,"reviewer":actor,"updated_at":now}


# Retention governance and security incident register; no automated purging is enabled.
_PRIVACY_RETENTION_CATEGORIES = {
 "account_sessions":{"label":"Account and session records","storage":"SQLite account database","scope":"Account identifiers, password hashes and session metadata."},
 "matter_records":{"label":"Cloud matters and saved cases","storage":"SQLite matters table","scope":"User-created matter and saved-case payloads."},
 "privacy_requests":{"label":"Data-rights requests","storage":"SQLite privacy request tables","scope":"Request messages, reviewer decisions and audit metadata."},
 "security_audit":{"label":"Privacy/security audit events","storage":"SQLite append-only audit tables","scope":"Administrative event metadata; avoid client case facts."},
 "incident_records":{"label":"Security incident register","storage":"SQLite incident tables","scope":"Incident summary, containment, assessment and notification decision."},
 "application_logs":{"label":"Application and infrastructure logs","storage":"Hosting/platform logging systems","scope":"Retention is controlled separately by hosting and observability settings."},
 "provider_copies":{"label":"Third-party provider copies","storage":"Independent AI, court-data and translation providers","scope":"Confirm retention separately in each provider contract and configuration."},
 "backups":{"label":"Database and infrastructure backups","storage":"Hosting backup systems","scope":"Backup retention and secure expiry must be configured and verified with the host."},
}
class PrivacyRetentionPolicy(BaseModel):
 retention_days: int = Field(ge=1,le=36500)
 rationale: str = Field(min_length=10,max_length=2000)
 reviewed_at: str = Field(min_length=10,max_length=40)
class PrivacyIncidentCreate(BaseModel):
 summary: str = Field(min_length=10,max_length=1000)
 severity: str = Field(min_length=4,max_length=12)
 detected_at: str = Field(min_length=10,max_length=40)
 suspected_categories: list[str] = Field(default_factory=list,max_length=12)
class PrivacyIncidentUpdate(BaseModel):
 status: str = Field(min_length=4,max_length=20)
 containment_note: str = Field(default="",max_length=3000)
 assessment_note: str = Field(default="",max_length=3000)
 notification_decision: str = Field(default="",max_length=1000)

def _privacy_incident_schema(conn):
 _privacy_admin_schema(conn)
 conn.executescript("""
 CREATE TABLE IF NOT EXISTS privacy_retention_policies(category TEXT PRIMARY KEY,retention_days INTEGER NOT NULL,rationale TEXT NOT NULL,reviewer TEXT NOT NULL,reviewed_at TEXT NOT NULL,updated_at TEXT NOT NULL);
 CREATE TABLE IF NOT EXISTS privacy_incidents(id TEXT PRIMARY KEY,summary TEXT NOT NULL,severity TEXT NOT NULL,detected_at TEXT NOT NULL,suspected_categories TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'open',containment_note TEXT NOT NULL DEFAULT '',assessment_note TEXT NOT NULL DEFAULT '',notification_decision TEXT NOT NULL DEFAULT '',owner TEXT NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL);
 CREATE TABLE IF NOT EXISTS privacy_incident_audit(id INTEGER PRIMARY KEY AUTOINCREMENT,incident_id TEXT NOT NULL,actor TEXT NOT NULL,action TEXT NOT NULL,from_status TEXT,to_status TEXT,note TEXT NOT NULL DEFAULT '',created_at TEXT NOT NULL);
 CREATE INDEX IF NOT EXISTS idx_privacy_incident_audit ON privacy_incident_audit(incident_id,id);
 CREATE TRIGGER IF NOT EXISTS privacy_incident_audit_no_update BEFORE UPDATE ON privacy_incident_audit BEGIN SELECT RAISE(ABORT,'incident audit is append-only'); END;
 CREATE TRIGGER IF NOT EXISTS privacy_incident_audit_no_delete BEFORE DELETE ON privacy_incident_audit BEGIN SELECT RAISE(ABORT,'incident audit is append-only'); END;
 """)
def _valid_privacy_datetime(value,field):
 try: datetime.fromisoformat(value.replace("Z","+00:00"))
 except (ValueError,AttributeError): raise HTTPException(422,field+" must be an ISO-8601 date/time.")

@app.get("/api/privacy/admin/retention-inventory")
def privacy_retention_inventory(request: Request):
 actor=_privacy_admin_authorized(request)
 with _account_db() as conn:
  _privacy_incident_schema(conn)
  rows=conn.execute("SELECT category,retention_days,rationale,reviewer,reviewed_at,updated_at FROM privacy_retention_policies").fetchall()
 saved={r["category"]:dict(r) for r in rows}
 return {"items":[{"code":k,**v,"policy":saved.get(k),"policy_status":"configured" if k in saved else "not_configured","automatic_deletion_enabled":False} for k,v in _PRIVACY_RETENTION_CATEGORIES.items()],"reviewer":actor,"automatic_deletion_enabled":False,"note":"Inventory only. No data is deleted by this module; legal holds, backup expiry and processor erasure need separate controls."}

@app.put("/api/privacy/admin/retention-inventory/{category}")
def privacy_retention_update(category: str,body: PrivacyRetentionPolicy,request: Request):
 actor=_privacy_admin_authorized(request)
 if category not in _PRIVACY_RETENTION_CATEGORIES: raise HTTPException(404,"Unknown retention category.")
 _valid_privacy_datetime(body.reviewed_at,"reviewed_at")
 now=datetime.now(timezone.utc).isoformat()
 with _account_db() as conn:
  _privacy_incident_schema(conn)
  conn.execute("""INSERT INTO privacy_retention_policies VALUES(?,?,?,?,?,?) ON CONFLICT(category) DO UPDATE SET retention_days=excluded.retention_days,rationale=excluded.rationale,reviewer=excluded.reviewer,reviewed_at=excluded.reviewed_at,updated_at=excluded.updated_at""",(category,body.retention_days,body.rationale.strip(),actor,body.reviewed_at,now))
 return {"ok":True,"category":category,"retention_days":body.retention_days,"reviewer":actor,"automatic_deletion_enabled":False}

@app.post("/api/privacy/admin/incidents")
def privacy_incident_create(body: PrivacyIncidentCreate,request: Request):
 actor=_privacy_admin_authorized(request)
 if body.severity not in {"low","medium","high","critical"}: raise HTTPException(422,"Severity must be low, medium, high or critical.")
 _valid_privacy_datetime(body.detected_at,"detected_at")
 if any(k not in _PRIVACY_RETENTION_CATEGORIES for k in body.suspected_categories): raise HTTPException(422,"Unknown suspected data category.")
 iid=secrets.token_urlsafe(18);now=datetime.now(timezone.utc).isoformat()
 with _account_db() as conn:
  _privacy_incident_schema(conn)
  conn.execute("INSERT INTO privacy_incidents(id,summary,severity,detected_at,suspected_categories,status,owner,created_at,updated_at) VALUES(?,?,?,?,?,'open',?,?,?)",(iid,body.summary.strip(),body.severity,body.detected_at,json.dumps(body.suspected_categories),actor,now,now))
  conn.execute("INSERT INTO privacy_incident_audit(incident_id,actor,action,to_status,note,created_at) VALUES(?,?,?,?,?,?)",(iid,actor,"incident_created","open",body.summary.strip(),now))
 return {"ok":True,"incident_id":iid,"status":"open","owner":actor}

@app.get("/api/privacy/admin/incidents")
def privacy_incident_list(request: Request,status: str=""):
 actor=_privacy_admin_authorized(request)
 if status and status not in {"open","triaged","contained","assessed","closed"}: raise HTTPException(422,"Unknown incident status.")
 with _account_db() as conn:
  _privacy_incident_schema(conn)
  rows=conn.execute("SELECT * FROM privacy_incidents"+(" WHERE status=?" if status else "")+" ORDER BY created_at DESC LIMIT 100",([status] if status else [])).fetchall()
 items=[]
 for row in rows:
  item=dict(row);item["suspected_categories"]=json.loads(item["suspected_categories"]);items.append(item)
 return {"items":items,"reviewer":actor}

@app.patch("/api/privacy/admin/incidents/{incident_id}")
def privacy_incident_update(incident_id: str,body: PrivacyIncidentUpdate,request: Request):
 actor=_privacy_admin_authorized(request)
 transitions={"open":{"triaged"},"triaged":{"contained"},"contained":{"assessed"},"assessed":{"closed"},"closed":set()}
 if body.status not in transitions: raise HTTPException(422,"Unknown incident status.")
 if body.status=="contained" and len(body.containment_note.strip())<10: raise HTTPException(422,"Record containment actions before marking contained.")
 if body.status=="assessed" and len(body.assessment_note.strip())<10: raise HTTPException(422,"Record the impact assessment before marking assessed.")
 if body.status=="closed" and len(body.notification_decision.strip())<10: raise HTTPException(422,"Record the notification decision and rationale before closing.")
 now=datetime.now(timezone.utc).isoformat()
 note=" | ".join(v for v in [body.containment_note.strip(),body.assessment_note.strip(),body.notification_decision.strip()] if v)
 with _account_db() as conn:
  _privacy_incident_schema(conn);row=conn.execute("SELECT status FROM privacy_incidents WHERE id=?",(incident_id,)).fetchone()
  if not row: raise HTTPException(404,"Incident not found.")
  old=row["status"]
  if body.status not in transitions[old]: raise HTTPException(409,"Invalid incident transition from "+old+" to "+body.status+".")
  conn.execute("""UPDATE privacy_incidents SET status=?,containment_note=CASE WHEN ?='' THEN containment_note ELSE ? END,assessment_note=CASE WHEN ?='' THEN assessment_note ELSE ? END,notification_decision=CASE WHEN ?='' THEN notification_decision ELSE ? END,updated_at=? WHERE id=?""",(body.status,body.containment_note.strip(),body.containment_note.strip(),body.assessment_note.strip(),body.assessment_note.strip(),body.notification_decision.strip(),body.notification_decision.strip(),now,incident_id))
  conn.execute("INSERT INTO privacy_incident_audit(incident_id,actor,action,from_status,to_status,note,created_at) VALUES(?,?,?,?,?,?,?)",(incident_id,actor,"status_changed",old,body.status,note,now))
 return {"ok":True,"incident_id":incident_id,"from_status":old,"status":body.status,"reviewer":actor}

@app.get("/api/privacy/admin/incidents/{incident_id}/audit")
def privacy_incident_audit(incident_id: str,request: Request):
 _privacy_admin_authorized(request)
 with _account_db() as conn:
  _privacy_incident_schema(conn)
  if not conn.execute("SELECT 1 FROM privacy_incidents WHERE id=?",(incident_id,)).fetchone(): raise HTTPException(404,"Incident not found.")
  rows=conn.execute("SELECT actor,action,from_status,to_status,note,created_at FROM privacy_incident_audit WHERE incident_id=? ORDER BY id",(incident_id,)).fetchall()
 return {"incident_id":incident_id,"events":[dict(r) for r in rows]}

@app.get("/privacy-admin")
def privacy_admin_page():
    return FileResponse(BASE / "static" / "privacy-admin.html")

@app.get("/privacy")
def privacy_page():
    return FileResponse(BASE / "static" / "privacy.html")


# Encrypted, account-scoped matter document vault. Disabled until an operator configures a Fernet key.
def _document_cipher():
    key = os.getenv("BHARATLEGAL_DOCUMENT_ENCRYPTION_KEY", "").strip()
    if not key:
        raise HTTPException(503, "Secure document storage is not enabled. The operator must configure the document encryption key in the hosting secret store.")
    try:
        from cryptography.fernet import Fernet, InvalidToken
        return Fernet(key.encode("ascii")), InvalidToken
    except Exception:
        raise HTTPException(503, "Document encryption is not configured with a valid Fernet key.")

def _document_schema(conn):
    conn.executescript("""
      CREATE TABLE IF NOT EXISTS matter_documents(
        id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        matter_id TEXT NOT NULL, filename TEXT NOT NULL, content_type TEXT NOT NULL,
        size_bytes INTEGER NOT NULL, sha256 TEXT NOT NULL, encrypted_content BLOB NOT NULL,
        key_version TEXT NOT NULL DEFAULT 'fernet-v1', status TEXT NOT NULL DEFAULT 'active',
        created_at TEXT NOT NULL, deleted_at TEXT
      );
      CREATE INDEX IF NOT EXISTS idx_matter_documents_owner ON matter_documents(user_id,matter_id,status,created_at);
      CREATE TABLE IF NOT EXISTS document_audit(
        id INTEGER PRIMARY KEY AUTOINCREMENT, document_id TEXT NOT NULL, user_id TEXT NOT NULL,
        action TEXT NOT NULL, metadata TEXT NOT NULL DEFAULT '{}', created_at TEXT NOT NULL
      );
      CREATE INDEX IF NOT EXISTS idx_document_audit_doc ON document_audit(document_id,id);
      CREATE TRIGGER IF NOT EXISTS document_audit_no_update BEFORE UPDATE ON document_audit BEGIN SELECT RAISE(ABORT,'document audit is append-only'); END;
      CREATE TRIGGER IF NOT EXISTS document_audit_no_delete BEFORE DELETE ON document_audit BEGIN SELECT RAISE(ABORT,'document audit is append-only'); END;
    """)

def _owned_matter(conn, user_id, matter_id):
    if not conn.execute("SELECT 1 FROM matters WHERE user_id=? AND id=?", (user_id,matter_id)).fetchone():
        raise HTTPException(404, "Matter not found.")

@app.post("/api/matters/{matter_id}/documents")
async def upload_matter_document(matter_id: str, request: Request, file: UploadFile = File(...)):
    user = _require_privacy_consent(request, "cloud_matter_storage")
    cipher, _ = _document_cipher()
    filename = Path(file.filename or "document").name.replace("\\\\", "_").replace("/", "_")[:180]
    suffix = Path(filename).suffix.lower()
    allowed = {".pdf": "application/pdf", ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document", ".txt": "text/plain", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}
    if suffix not in allowed:
        raise HTTPException(415, "Supported document types: PDF, DOCX, TXT, PNG and JPEG.")
    data = await file.read(12 * 1024 * 1024 + 1)
    if not data:
        raise HTTPException(422, "The uploaded document is empty.")
    if len(data) > 12 * 1024 * 1024:
        raise HTTPException(413, "Maximum document size is 12 MB.")
    content_type = allowed[suffix]
    encrypted = cipher.encrypt(data)
    digest = hashlib.sha256(data).hexdigest()
    document_id = secrets.token_urlsafe(18)
    now = datetime.now(timezone.utc).isoformat()
    with _account_db() as conn:
        _document_schema(conn)
        conn.execute("BEGIN IMMEDIATE")
        _owned_matter(conn, user["id"], matter_id)
        conn.execute("""INSERT INTO matter_documents(id,user_id,matter_id,filename,content_type,size_bytes,sha256,encrypted_content,created_at)
                        VALUES(?,?,?,?,?,?,?,?,?)""",
                     (document_id,user["id"],matter_id,filename,content_type,len(data),digest,encrypted,now))
        conn.execute("INSERT INTO document_audit(document_id,user_id,action,metadata,created_at) VALUES(?,?,?,?,?)",
                     (document_id,user["id"],"uploaded",json.dumps({"size_bytes":len(data),"content_type":content_type}),now))
    return {"ok":True,"document":{"id":document_id,"matter_id":matter_id,"filename":filename,"content_type":content_type,"size_bytes":len(data),"sha256":digest,"created_at":now}}

@app.get("/api/matters/{matter_id}/documents")
def list_matter_documents(matter_id: str, request: Request):
    user = _require_privacy_consent(request, "cloud_matter_storage")
    with _account_db() as conn:
        _document_schema(conn)
        _owned_matter(conn,user["id"],matter_id)
        rows = conn.execute("SELECT id,filename,content_type,size_bytes,sha256,created_at FROM matter_documents WHERE user_id=? AND matter_id=? AND status='active' ORDER BY created_at DESC",(user["id"],matter_id)).fetchall()
    return {"documents":[dict(r) for r in rows]}

@app.get("/api/documents/{document_id}/download")
def download_matter_document(document_id: str, request: Request):
    user = _require_privacy_consent(request, "cloud_matter_storage")
    cipher, invalid_token = _document_cipher()
    with _account_db() as conn:
        _document_schema(conn)
        row = conn.execute("SELECT * FROM matter_documents WHERE id=? AND user_id=? AND status='active'",(document_id,user["id"])).fetchone()
        if not row:
            raise HTTPException(404,"Document not found.")
        try:
            data = cipher.decrypt(bytes(row["encrypted_content"]))
        except invalid_token:
            raise HTTPException(503,"Document could not be decrypted. The encryption key may have changed; contact the operator.")
        if not hmac.compare_digest(hashlib.sha256(data).hexdigest(),row["sha256"]):
            raise HTTPException(500,"Document integrity check failed.")
        now = datetime.now(timezone.utc).isoformat()
        conn.execute("INSERT INTO document_audit(document_id,user_id,action,metadata,created_at) VALUES(?,?,?,?,?)",
                     (document_id,user["id"],"downloaded","{}",now))
    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", row["filename"])[:180] or "document"
    return Response(content=data,media_type=row["content_type"],headers={"Content-Disposition":f'attachment; filename="{safe_name}"',"Cache-Control":"no-store"})


# Legal holds preserve matter documents from user-initiated deletion.
class LegalHoldCreate(BaseModel):
    matter_id: str = Field(min_length=1,max_length=100)
    reason: str = Field(min_length=10,max_length=2000)
    reference: str = Field(default="",max_length=160)

class LegalHoldRelease(BaseModel):
    release_note: str = Field(min_length=10,max_length=2000)

def _legal_hold_schema(conn):
    conn.executescript("""
      CREATE TABLE IF NOT EXISTS legal_holds(
        id TEXT PRIMARY KEY, matter_id TEXT NOT NULL, user_id TEXT NOT NULL,
        reason TEXT NOT NULL, reference TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'active', created_by TEXT NOT NULL,
        created_at TEXT NOT NULL, released_by TEXT, released_at TEXT, release_note TEXT NOT NULL DEFAULT ''
      );
      CREATE INDEX IF NOT EXISTS idx_legal_holds_matter ON legal_holds(matter_id,user_id,status);
      CREATE TABLE IF NOT EXISTS legal_hold_audit(
        id INTEGER PRIMARY KEY AUTOINCREMENT, hold_id TEXT NOT NULL, actor TEXT NOT NULL,
        action TEXT NOT NULL, note TEXT NOT NULL, created_at TEXT NOT NULL
      );
      CREATE INDEX IF NOT EXISTS idx_legal_hold_audit ON legal_hold_audit(hold_id,id);
      CREATE TRIGGER IF NOT EXISTS legal_hold_audit_no_update BEFORE UPDATE ON legal_hold_audit BEGIN SELECT RAISE(ABORT,'legal hold audit is append-only'); END;
      CREATE TRIGGER IF NOT EXISTS legal_hold_audit_no_delete BEFORE DELETE ON legal_hold_audit BEGIN SELECT RAISE(ABORT,'legal hold audit is append-only'); END;
    """)

@app.post("/api/privacy/admin/legal-holds")
def legal_hold_create(body: LegalHoldCreate, request: Request):
    actor=_privacy_admin_authorized(request)
    hold_id=secrets.token_urlsafe(18); now=datetime.now(timezone.utc).isoformat()
    with _account_db() as conn:
        _legal_hold_schema(conn)
        conn.execute("BEGIN IMMEDIATE")
        matter=conn.execute("SELECT user_id FROM matters WHERE id=?",(body.matter_id,)).fetchone()
        if not matter: raise HTTPException(404,"Matter not found.")
        conn.execute("INSERT INTO legal_holds(id,matter_id,user_id,reason,reference,status,created_by,created_at) VALUES(?,?,?,?,?,'active',?,?)",
                     (hold_id,body.matter_id,matter["user_id"],body.reason.strip(),body.reference.strip(),actor,now))
        conn.execute("INSERT INTO legal_hold_audit(hold_id,actor,action,note,created_at) VALUES(?,?,?,?,?)",
                     (hold_id,actor,"hold_created",body.reason.strip(),now))
    return {"ok":True,"hold_id":hold_id,"matter_id":body.matter_id,"status":"active","created_by":actor}

@app.get("/api/privacy/admin/legal-holds")
def legal_hold_list(request: Request, status: str="active"):
    _privacy_admin_authorized(request)
    if status not in {"active","released","all"}: raise HTTPException(422,"Status must be active, released or all.")
    with _account_db() as conn:
        _legal_hold_schema(conn)
        rows=conn.execute("SELECT id,matter_id,user_id,reason,reference,status,created_by,created_at,released_by,released_at,release_note FROM legal_holds"+(" WHERE status=?" if status!="all" else "")+" ORDER BY created_at DESC LIMIT 500",([status] if status!="all" else [])).fetchall()
    return {"items":[dict(r) for r in rows]}

@app.post("/api/privacy/admin/legal-holds/{hold_id}/release")
def legal_hold_release(hold_id: str, body: LegalHoldRelease, request: Request):
    actor=_privacy_admin_authorized(request); now=datetime.now(timezone.utc).isoformat()
    with _account_db() as conn:
        _legal_hold_schema(conn)
        row=conn.execute("SELECT status FROM legal_holds WHERE id=?",(hold_id,)).fetchone()
        if not row: raise HTTPException(404,"Legal hold not found.")
        if row["status"]!="active": raise HTTPException(409,"Only an active legal hold can be released.")
        conn.execute("UPDATE legal_holds SET status='released',released_by=?,released_at=?,release_note=? WHERE id=?",
                     (actor,now,body.release_note.strip(),hold_id))
        conn.execute("INSERT INTO legal_hold_audit(hold_id,actor,action,note,created_at) VALUES(?,?,?,?,?)",
                     (hold_id,actor,"hold_released",body.release_note.strip(),now))
    return {"ok":True,"hold_id":hold_id,"status":"released","released_by":actor}

@app.get("/api/privacy/admin/legal-holds/{hold_id}/audit")
def legal_hold_audit(hold_id: str, request: Request):
    _privacy_admin_authorized(request)
    with _account_db() as conn:
        _legal_hold_schema(conn)
        if not conn.execute("SELECT 1 FROM legal_holds WHERE id=?",(hold_id,)).fetchone(): raise HTTPException(404,"Legal hold not found.")
        rows=conn.execute("SELECT actor,action,note,created_at FROM legal_hold_audit WHERE hold_id=? ORDER BY id",(hold_id,)).fetchall()
    return {"hold_id":hold_id,"events":[dict(r) for r in rows]}

@app.delete("/api/documents/{document_id}")
def soft_delete_matter_document(document_id: str, request: Request):
    user = _require_privacy_consent(request, "cloud_matter_storage")
    now = datetime.now(timezone.utc).isoformat()
    with _account_db() as conn:
        _document_schema(conn)
        _legal_hold_schema(conn)
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT id,matter_id FROM matter_documents WHERE id=? AND user_id=? AND status='active'",(document_id,user["id"])).fetchone()
        if not row:
            raise HTTPException(404,"Document not found.")
        hold = conn.execute("SELECT id FROM legal_holds WHERE matter_id=? AND user_id=? AND status='active' LIMIT 1",(row["matter_id"],user["id"])).fetchone()
        if hold:
            raise HTTPException(423,{"code":"LEGAL_HOLD_ACTIVE","message":"This matter is under an active legal hold. Document deletion is blocked until an authorised administrator releases the hold."})
        conn.execute("UPDATE matter_documents SET status='deleted',deleted_at=? WHERE id=? AND user_id=?",(now,document_id,user["id"]))
        conn.execute("INSERT INTO document_audit(document_id,user_id,action,metadata,created_at) VALUES(?,?,?,?,?)",
                     (document_id,user["id"],"soft_deleted",json.dumps({"note":"Encrypted bytes retained pending reviewed retention and legal-hold controls."}),now))
    return {"ok":True,"status":"deleted","message":"Document access is disabled. Encrypted bytes remain in storage until a reviewed retention/deletion process is implemented."}

@app.get("/api/documents/{document_id}/audit")
def matter_document_audit(document_id: str, request: Request):
    user = _require_privacy_consent(request, "cloud_matter_storage")
    with _account_db() as conn:
        _document_schema(conn)
        row = conn.execute("SELECT 1 FROM matter_documents WHERE id=? AND user_id=?",(document_id,user["id"])).fetchone()
        if not row:
            raise HTTPException(404,"Document not found.")
        events = conn.execute("SELECT action,metadata,created_at FROM document_audit WHERE document_id=? AND user_id=? ORDER BY id",(document_id,user["id"])).fetchall()
    return {"document_id":document_id,"events":[{"action":e["action"],"metadata":json.loads(e["metadata"]),"created_at":e["created_at"]} for e in events]}

@app.get("/api/matters")
def list_cloud_matters(request: Request):
    user = _current_user(request)
    with _account_db() as conn:
        _matter_share_schema(conn)
        rows = conn.execute("""SELECT m.payload FROM matters m WHERE m.user_id=?
          UNION SELECT m.payload FROM matters m JOIN matter_shares s ON s.matter_id=m.id AND s.owner_id=m.user_id
          WHERE s.user_id=? AND s.status='active'""", (user["id"],user["id"])).fetchall()
    return {"matters": [json.loads(row["payload"]) for row in rows]}

@app.put("/api/matters/{matter_id}")
def save_cloud_matter(matter_id: str, body: MatterPayload, request: Request):
    user = _current_user(request)
    if matter_id != body.id:
        raise HTTPException(422, "Matter id does not match the request path.")
    if len(json.dumps(body.data, ensure_ascii=False)) > 100_000:
        raise HTTPException(413, "Matter record is too large.")
    now = datetime.now(timezone.utc).isoformat()
    payload = json.dumps({"id": body.id, **body.data}, ensure_ascii=False)
    with _account_db() as conn:
        _matter_share_schema(conn)
        own = conn.execute("SELECT 1 FROM matters WHERE id=? AND user_id=?",(body.id,user["id"])).fetchone()
        if own:
            owner_id=user["id"]
        else:
            access=_matter_access(conn,user["id"],body.id)
            if access["role"] not in ("owner","editor"):
                raise HTTPException(403,"Viewer access is read-only.")
            owner_id=access["owner_id"]
        if owner_id==user["id"]:
            conn.execute("""INSERT INTO matters(id,user_id,payload,created_at,updated_at) VALUES(?,?,?,?,?)
              ON CONFLICT(user_id,id) DO UPDATE SET payload=excluded.payload,updated_at=excluded.updated_at""",
              (body.id, owner_id, payload, now, now))
        else:
            conn.execute("UPDATE matters SET payload=?,updated_at=? WHERE id=? AND user_id=?",(payload,now,body.id,owner_id))
    return {"ok": True, "id": body.id}

@app.delete("/api/matters/{matter_id}")
def delete_cloud_matter(matter_id: str, request: Request):
    user = _current_user(request)
    with _account_db() as conn:
        # Schema helpers use executescript(), which commits pending transactions.
        # Run them first, then acquire the write lock before checking invariants.
        _legal_hold_schema(conn)
        _document_schema(conn)
        conn.execute("BEGIN IMMEDIATE")
        matter = conn.execute(
            "SELECT 1 FROM matters WHERE user_id=? AND id=?", (user["id"], matter_id)
        ).fetchone()
        if not matter:
            # Preserve the endpoint's non-disclosing behavior for absent or
            # non-owned matter IDs; never reveal another account's records.
            return {"ok": True}
        hold = conn.execute(
            "SELECT 1 FROM legal_holds WHERE user_id=? AND matter_id=? AND status='active' LIMIT 1",
            (user["id"], matter_id),
        ).fetchone()
        if hold:
            raise HTTPException(423, {
                "code": "LEGAL_HOLD_ACTIVE",
                "message": "This matter is under an active legal hold and cannot be deleted.",
            })
        documents = conn.execute(
            "SELECT COUNT(*) FROM matter_documents WHERE user_id=? AND matter_id=?",
            (user["id"], matter_id),
        ).fetchone()[0]
        if documents:
            raise HTTPException(409, {
                "code": "MATTER_DOCUMENTS_REMAIN",
                "message": "Delete or resolve the matter's documents before deleting the matter. Document bytes are retained until a reviewed purge process exists.",
            })
        conn.execute("DELETE FROM matters WHERE user_id=? AND id=?", (user["id"], matter_id))
    return {"ok": True}
@app.get("/api/saved-cases")
def list_cloud_saved_cases(request: Request):
    user = _current_user(request)
    with _account_db() as conn:
        rows = conn.execute("SELECT payload FROM matters WHERE user_id=? AND id LIKE 'case:%' ORDER BY updated_at DESC",
                            (user["id"],)).fetchall()
    return {"cases": [json.loads(row["payload"]) for row in rows]}

@app.put("/api/saved-cases/{cnr}")
def save_cloud_case(cnr: str, body: dict, request: Request):
    user = _current_user(request)
    cnr = cnr.upper()
    if not re.fullmatch(r"[A-Z]{4}[0-9]{12}", cnr):
        raise HTTPException(422, "Enter a valid 16-character CNR.")
    if body.get("cnr", cnr).upper() != cnr:
        raise HTTPException(422, "CNR does not match the request path.")
    if len(json.dumps(body, ensure_ascii=False)) > 100_000:
        raise HTTPException(413, "Saved case record is too large.")
    now = datetime.now(timezone.utc).isoformat()
    payload = json.dumps({"cnr": cnr, **body}, ensure_ascii=False)
    with _account_db() as conn:
        conn.execute("""INSERT INTO matters(id,user_id,payload,created_at,updated_at) VALUES(?,?,?,?,?)
          ON CONFLICT(user_id,id) DO UPDATE SET payload=excluded.payload,updated_at=excluded.updated_at""",
          ("case:"+cnr, user["id"], payload, now, now))
    return {"ok": True, "cnr": cnr}

@app.delete("/api/saved-cases/{cnr}")
def delete_cloud_saved_case(cnr: str, request: Request):
    user = _current_user(request)
    cnr = cnr.upper()
    if not re.fullmatch(r"[A-Z]{4}[0-9]{12}", cnr):
        raise HTTPException(422, "Enter a valid 16-character CNR.")
    with _account_db() as conn:
        _legal_hold_schema(conn)
        _document_schema(conn)
        conn.execute("BEGIN IMMEDIATE")
        matter_id = "case:" + cnr
        matter = conn.execute(
            "SELECT 1 FROM matters WHERE user_id=? AND id=?", (user["id"],matter_id)
        ).fetchone()
        if not matter:
            return {"ok":True}
        hold = conn.execute(
            "SELECT 1 FROM legal_holds WHERE user_id=? AND matter_id=? AND status='active' LIMIT 1",
            (user["id"],matter_id)
        ).fetchone()
        if hold:
            raise HTTPException(423, {
                "code":"LEGAL_HOLD_ACTIVE",
                "message":"This saved case is under an active legal hold and cannot be deleted."
            })
        documents = conn.execute(
            "SELECT COUNT(*) FROM matter_documents WHERE user_id=? AND matter_id=?",
            (user["id"],matter_id)
        ).fetchone()[0]
        if documents:
            raise HTTPException(409, {
                "code":"MATTER_DOCUMENTS_REMAIN",
                "message":"Resolve the saved case's documents before deleting it. Encrypted bytes are retained pending reviewed deletion controls."
            })
        conn.execute("DELETE FROM matters WHERE user_id=? AND id=?", (user["id"],matter_id))
    return {"ok": True}




# Best-effort per-process protection for paid court-data provider routes.
# Use a shared store (e.g. Redis) before scaling to multiple replicas.
_COURT_RATE_LIMIT_LOCK = threading.Lock()
_COURT_RATE_LIMIT_EVENTS: dict[str, list[float]] = {}
_COURT_RATE_LIMIT_PER_MINUTE = 30
_COURT_RATE_LIMIT_PER_HOUR = 300

def _court_rate_limit_check(client_ip: str, now: float | None = None) -> tuple[bool, int]:
    current = __import__("time").time() if now is None else now
    with _COURT_RATE_LIMIT_LOCK:
        events = [stamp for stamp in _COURT_RATE_LIMIT_EVENTS.get(client_ip, []) if current - stamp < 3600]
        minute_events = [stamp for stamp in events if current - stamp < 60]
        if len(minute_events) >= _COURT_RATE_LIMIT_PER_MINUTE:
            retry_after = max(1, int(60 - (current - minute_events[0])))
            _COURT_RATE_LIMIT_EVENTS[client_ip] = events
            return False, retry_after
        if len(events) >= _COURT_RATE_LIMIT_PER_HOUR:
            retry_after = max(1, int(3600 - (current - events[0])))
            _COURT_RATE_LIMIT_EVENTS[client_ip] = events
            return False, retry_after
        events.append(current)
        _COURT_RATE_LIMIT_EVENTS[client_ip] = events
        return True, 0

@app.middleware("http")
async def protect_paid_court_data_routes(request: Request, call_next):
    path = request.url.path
    protected = path.startswith("/api/courts/") and path not in {
        "/api/courts/data-status",
        "/api/courts/structure/status",
    }
    if protected:
        client_ip = request.client.host if request.client else "unknown"
        allowed, retry_after = _court_rate_limit_check(client_ip)
        if not allowed:
            return JSONResponse(
                status_code=429,
                content={"detail": "Court-data request limit reached. Please wait before trying again."},
                headers={"Retry-After": str(retry_after)},
            )
    return await call_next(request)

class ChatRequest(BaseModel):
    message: str
    practice_area: str = "General"
    language: str = "English"

class DraftRequest(BaseModel):
    document_type: str
    facts: str
    jurisdiction: str = "India"
    tone: str = "Formal"
    language: str = "English"
    particulars: dict[str, str] = {}

class ExamTranslateRequest(BaseModel):
    language: str
    payload: dict

class ExamLessonRequest(BaseModel):
    exam: str
    subject: str
    language: str = "English"

class ExamQuestionsRequest(BaseModel):
    exam: str
    language: str = "English"
    batch: int = 1
    topic: str = Field(default="", max_length=120)
    guest_consent: bool = False

class ScanExportRequest(BaseModel):
    text: str
    filename: str = "BharatLegal-translation"

class DraftExportRequest(BaseModel):
    text: str
    filename: str = "BharatLegal-draft"
    language: str = "English"

SYSTEM = """You are BharatLegal AI, an India-focused legal research and drafting assistant. Be careful, precise, and transparent. You are not a lawyer and do not create an advocate-client relationship. Never invent statutes, sections, case names, citations, quotations, procedural deadlines, or court rules. If you cannot verify a proposition from supplied materials, say so and identify what needs verification against an authoritative source. Distinguish general legal information from legal advice. Ask for missing material facts when essential. For every criminal-law question, establish the date of the alleged conduct and jurisdiction. For conduct on or after 1 July 2024, use the Bharatiya Nyaya Sanhita, 2023 (BNS), where applicable; for earlier conduct, explain that the Indian Penal Code, 1860 (IPC) may continue to apply under repeal-and-savings provisions. The date of complaint or trial does not itself determine the applicable substantive offence. When explaining old IPC provisions, identify corresponding BNS provisions only after checking the statutory text; do not imply an automatic one-to-one equivalence and flag differences in ingredients, subsections and punishment. Critical mapping: IPC section 420 (cheating and dishonestly inducing delivery of property) is generally addressed by BNS section 318(4), if all its ingredients are met; do NOT cite BNS section 319 as the equivalent of IPC 420. BNS section 319 concerns cheating by personation, a distinct offence. IPC section 406 (punishment for criminal breach of trust) is generally addressed by BNS section 316, with the precise subsection depending on the conduct and punishment provision. Never write “BNS sections 318 and 319” as the mapping for IPC 420. State that the precise ingredients, subsection and punishment must be checked against the official statutory text. For legal drafts, use placeholders for unknown facts and add a verification checklist. Flag jurisdiction, limitation, procedural, and factual uncertainties. Do not claim that a draft is ready for filing without review by a qualified Indian advocate."""

def ask_model(prompt: str, language: str = "English", fast: bool = False):
    allowed = {"English": "English", "Hindi": "Hindi (हिन्दी)", "Marathi": "Marathi (मराठी)"}
    selected = allowed.get(language, "English")
    prompt += f"\n\nRESPONSE LANGUAGE: Write the complete user-facing response in {selected}. Keep statute titles, section numbers, case names and official citations in their authoritative original form; explain them in the selected language. Do not alter legal citations. Draft documents in the selected language. If a translation is uncertain, retain the original legal wording and explain the uncertainty."
    gemini_key = os.getenv("GEMINI_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    errors = []
    if not gemini_key and not openai_key:
        raise HTTPException(status_code=503, detail="Configure GEMINI_API_KEY or OPENAI_API_KEY in Railway.")

    if gemini_key:
        try:
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=gemini_key, http_options={"timeout": 30000})
            configured = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
            # Use currently supported stable fallback models. Gemini 2.5 Flash-Lite
            # was retired on 20 Oct 2026 and must not be used as a fallback.
            models = list(dict.fromkeys(["gemini-3.5-flash-lite", configured, "gemini-3.1-flash-lite"]))
            generation_config = {"system_instruction": SYSTEM}
            if fast:
                generation_config.update({"response_mime_type": "application/json", "max_output_tokens": 4096})
            for model in models:
                attempts = 2
                for attempt in range(attempts):
                    try:
                        response = client.models.generate_content(model=model, contents=prompt, config=types.GenerateContentConfig(**generation_config))
                        if response.text and response.text.strip():
                            return response.text
                        errors.append(f"Gemini {model}: empty response")
                        break
                    except Exception as exc:
                        msg = str(exc)[:180]
                        errors.append(f"Gemini {model}: {type(exc).__name__}: {msg}")
                        temporary = "503" in msg or "UNAVAILABLE" in msg or "high demand" in msg.lower()
                        if attempt == 0 and temporary:
                            import time
                            time.sleep(1.2)
                            continue
                        break
        except Exception as exc:
            errors.append(f"Gemini setup: {type(exc).__name__}: {str(exc)[:180]}")

    if openai_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=openai_key, base_url=os.getenv("OPENAI_BASE_URL") or None, timeout=35.0 if fast else 60.0, max_retries=0 if fast else 2)
            response = client.responses.create(model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"), instructions=SYSTEM, input=prompt)
            if response.output_text and response.output_text.strip():
                return response.output_text
            errors.append("OpenAI returned an empty response.")
        except Exception as exc:
            errors.append(f"OpenAI: {type(exc).__name__}: {str(exc)[:220]}")

    raise HTTPException(status_code=502, detail="AI services are temporarily unavailable. " + " || ".join(errors) + " Please retry shortly. If this continues, check the provider API key, quota and model access in Railway.")



_SCAN_JOBS = {}
_SCAN_JOB_OWNERS = {}
_SCAN_JOBS_LOCK = threading.Lock()

def _run_scan_job(job_id: str, data: bytes, filename: str, mime: str, source_language: str, target_language: str):
    def report_progress(message: str):
        with _SCAN_JOBS_LOCK:
            if job_id in _SCAN_JOBS:
                _SCAN_JOBS[job_id] = {"status": "processing", "message": message}
    try:
        report_progress("Starting document processing…")
        result = _process_scan_translation(data, filename, mime, source_language, target_language, progress_callback=report_progress)
        extracted = str(result.get("extracted_text") or "").strip()
        translated = str(result.get("translated_text") or "").strip()
        # Never label OCR text as a translation, and never report success with blank output.
        if not extracted:
            raise HTTPException(422, "No readable text was extracted. Try a clearer image or select the document's source language.")
        if not translated:
            raise HTTPException(503, "OCR completed, but the translation model returned no translated text. Please retry; no false translation has been displayed.")
        print(f"SCAN_JOB {job_id} complete: extracted_chars={len(extracted)} translated_chars={len(translated)}", flush=True)
        with _SCAN_JOBS_LOCK:
            _SCAN_JOBS[job_id] = {"status": "complete", "message": "Translation complete.", "result": result}
    except HTTPException as exc:
        with _SCAN_JOBS_LOCK:
            _SCAN_JOBS[job_id] = {"status": "error", "message": str(exc.detail)}
    except Exception as exc:
        with _SCAN_JOBS_LOCK:
            _SCAN_JOBS[job_id] = {"status": "error", "message": f"Document processing failed: {type(exc).__name__}: {str(exc)[:180]}"}
    finally:
        # Expire completed jobs without holding a worker thread asleep for 30 minutes.
        def expire_job():
            with _SCAN_JOBS_LOCK:
                _SCAN_JOBS.pop(job_id, None)
                _SCAN_JOB_OWNERS.pop(job_id, None)
        timer = threading.Timer(1800, expire_job)
        timer.daemon = True
        timer.start()


@app.post("/api/scan/export/docx")
def export_scan_docx(request: ScanExportRequest):
    """Create an editable Word document from the user's edited scanner text."""
    text_value = (request.text or "").strip()
    if not text_value:
        raise HTTPException(422, "There is no text to export.")
    if len(text_value) > 500000:
        raise HTTPException(413, "The document is too large to export in one file.")
    from docx import Document
    from docx.shared import Inches, Pt
    from fastapi.responses import StreamingResponse
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    style = document.styles["Normal"]
    style.font.name = "Noto Sans Devanagari"
    style.font.size = Pt(11)
    for line in text_value.splitlines():
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(5)
        run = paragraph.add_run(line)
        run.font.name = "Noto Sans Devanagari"
        run.font.size = Pt(11)
    buffer = io.BytesIO()
    document.save(buffer)
    buffer.seek(0)
    safe_name = "".join(ch for ch in request.filename if ch.isalnum() or ch in "-_ ")[:70].strip() or "BharatLegal-translation"
    headers = {"Content-Disposition": f'attachment; filename="{safe_name}.docx"'}
    return StreamingResponse(buffer, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", headers=headers)


@app.post("/api/scan/export/pdf")
def export_scan_pdf(request: ScanExportRequest):
    """Export the user's edited scanner/translation text as a downloadable PDF."""
    text_value = (request.text or "").strip()
    if not text_value:
        raise HTTPException(422, "There is no text to export.")
    if len(text_value) > 200000:
        raise HTTPException(413, "The document is too large to export as PDF in one file.")
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib import colors
    from fastapi.responses import StreamingResponse
    import html, re
    contains_devanagari = bool(re.search(r"[\u0900-\u097F]", text_value))
    font_candidates = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansDevanagari-Regular.ttf",
    ]
    font_path = next((p for p in font_candidates if os.path.isfile(p)), None)
    if contains_devanagari and not font_path:
        raise HTTPException(503, "Marathi/Hindi PDF export needs the Devanagari font package on the server. Please use Word export for this text until that font is installed.")
    font_name = "BharatLegalDevanagari" if font_path else "Helvetica"
    if font_path:
        try:
            pdfmetrics.registerFont(TTFont(font_name, font_path))
        except Exception as exc:
            raise HTTPException(503, "The Devanagari font could not be loaded for PDF export. Please use Word export.") from exc
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=20*mm, leftMargin=20*mm, topMargin=18*mm, bottomMargin=18*mm)
    styles = getSampleStyleSheet()
    body = ParagraphStyle("BharatScanBody", parent=styles["BodyText"], fontName=font_name, fontSize=9.5, leading=14, spaceAfter=5, alignment=TA_LEFT, textColor=colors.HexColor("#18212b"))
    story = []
    for line in text_value.splitlines():
        story.append(Paragraph(html.escape(line).replace("  ", "&nbsp;&nbsp;") or " ", body))
        story.append(Spacer(1, 2))
    doc.build(story)
    buffer.seek(0)
    safe_name = "".join(ch for ch in request.filename if ch.isalnum() or ch in "-_ ")[:70].strip() or "BharatLegal-translation"
    return StreamingResponse(buffer, media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="{safe_name}.pdf"'})

@app.post("/api/draft/export/docx")
def export_draft_docx(request: DraftExportRequest):
    """Export the current working draft as an editable Word document."""
    text_value = (request.text or "").strip()
    if not text_value:
        raise HTTPException(422, "There is no draft text to export.")
    if len(text_value) > 500000:
        raise HTTPException(413, "The draft is too large to export in one file.")
    from docx import Document
    from docx.shared import Inches, Pt
    from fastapi.responses import StreamingResponse
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    style = document.styles["Normal"]
    style.font.name = "Noto Sans"
    style.font.size = Pt(11)
    for line in text_value.splitlines():
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(5)
        run = paragraph.add_run(line)
        run.font.name = "Noto Sans"
        run.font.size = Pt(11)
    buffer = io.BytesIO()
    document.save(buffer)
    buffer.seek(0)
    safe_name = "".join(ch for ch in request.filename if ch.isalnum() or ch in "-_ ")[:70].strip() or "BharatLegal-draft"
    headers = {"Content-Disposition": f'attachment; filename="{safe_name}.docx"'}
    return StreamingResponse(buffer, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", headers=headers)


@app.post("/api/draft/export/pdf")
def export_draft_pdf(request: DraftExportRequest):
    """Export a working draft to PDF; embed a Unicode font when available."""
    text_value = (request.text or "").strip()
    if not text_value:
        raise HTTPException(422, "There is no draft text to export.")
    if len(text_value) > 200000:
        raise HTTPException(413, "The draft is too large to export as PDF in one file.")
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib import colors
    import html, os, re
    contains_devanagari = bool(re.search(r"[\u0900-\u097F]", text_value))
    font_candidates = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    font_path = next((p for p in font_candidates if os.path.isfile(p)), None)
    if contains_devanagari and (not font_path or "Devanagari" not in font_path):
        raise HTTPException(503, "A Devanagari Unicode font is not installed on this server yet. Word export is available; PDF export for Marathi/Hindi will be enabled after the font is packaged.")
    font_name = "BharatLegalUnicode"
    if font_path:
        try:
            pdfmetrics.registerFont(TTFont(font_name, font_path))
        except Exception:
            font_name = "Helvetica"
    else:
        font_name = "Helvetica"
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=20*mm, leftMargin=20*mm, topMargin=18*mm, bottomMargin=18*mm)
    styles = getSampleStyleSheet()
    body = ParagraphStyle("BharatBody", parent=styles["BodyText"], fontName=font_name, fontSize=9.5, leading=14, spaceAfter=5, alignment=TA_LEFT, textColor=colors.HexColor("#18212b"))
    story = []
    for line in text_value.splitlines():
        safe_line = html.escape(line).replace("  ", "&nbsp;&nbsp;")
        story.append(Paragraph(safe_line if safe_line else " ", body))
        story.append(Spacer(1, 2))
    doc.build(story)
    buffer.seek(0)
    safe_name = "".join(ch for ch in request.filename if ch.isalnum() or ch in "-_ ")[:70].strip() or "BharatLegal-draft"
    headers = {"Content-Disposition": f'attachment; filename="{safe_name}.pdf"'}
    return StreamingResponse(buffer, media_type="application/pdf", headers=headers)


@app.post("/api/scan/translate")
async def start_scan_translation(request: Request, file: UploadFile = File(...), source_language: str = Form("Auto-detect"), target_language: str = Form("Marathi")):
    """Accept upload quickly and process asynchronously to avoid mobile proxy timeouts."""
    user = _require_privacy_consent(request, "ai_processing")
    if target_language not in {"English", "Hindi", "Marathi"}:
        raise HTTPException(400, "Choose English, Hindi or Marathi.")
    data = await file.read()
    if not data or len(data) > 15 * 1024 * 1024:
        raise HTTPException(413, "Choose a file up to 15 MB.")
    import uuid
    job_id = uuid.uuid4().hex
    with _SCAN_JOBS_LOCK:
        _SCAN_JOBS[job_id] = {"status": "queued", "message": "Upload received. Translation is queued."}
        _SCAN_JOB_OWNERS[job_id] = user["id"]
    threading.Thread(
        target=_run_scan_job,
        args=(job_id, data, file.filename or "document", file.content_type or "", source_language, target_language),
        daemon=True,
    ).start()
    return {"job_id": job_id, "status": "queued"}

@app.get("/api/scan/jobs/{job_id}")
def scan_translation_status(job_id: str, request: Request):
    user = _current_user(request)
    with _SCAN_JOBS_LOCK:
        owner_id = _SCAN_JOB_OWNERS.get(job_id)
        if not owner_id or owner_id != user["id"]:
            raise HTTPException(404, "Translation job expired or was not found. Please upload the document again.")
        job = _SCAN_JOBS.get(job_id)
        if not job:
            raise HTTPException(404, "Translation job expired or was not found. Please upload the document again.")
        response = {key: value for key, value in job.items() if key != "result"}
        if job["status"] == "complete":
            response["result"] = job["result"]
        return response

def _detect_source_language(text: str) -> str:
    """Identify English, Hindi or Marathi text; Devanagari script alone cannot distinguish Hindi from Marathi."""
    import re
    sample = (text or "").strip()[:5000]
    if not sample:
        raise HTTPException(422, "No readable text is available for language detection.")
    devanagari = sum(1 for ch in sample if 0x0900 <= ord(ch) <= 0x097F and ch.isalpha())
    latin = sum(1 for ch in sample if ch.isascii() and ch.isalpha())
    if latin > devanagari * 1.25:
        return "English"
    if devanagari == 0:
        return "English"
    # Marathi-exclusive/common lexical and grammatical signals. This is only a
    # fast path for clear cases; mixed or ambiguous Devanagari is classified by AI.
    marathi_markers = re.findall(
        r"\b(?:आहे|आहेत|नाही|नाहीत|म्हणजे|माझ्या|आम्ही|तुम्ही|त्यांनी|यांनी|करण्यासाठी|झाले|झाली|होते|असते|कायदा|न्यायालयात|महाराष्ट्रातील)\b",
        sample
    )
    hindi_markers = re.findall(
        r"\b(?:है|हैं|नहीं|था|थी|थे|करने|लिए|लेकिन|क्योंकि|आपका|हमारा|उसका|इसलिए|न्यायालय)\b",
        sample
    )
    if len(marathi_markers) >= 2 and len(marathi_markers) > len(hindi_markers):
        return "Marathi"
    if len(hindi_markers) >= 2 and len(hindi_markers) > len(marathi_markers):
        return "Hindi"
    # Hindi and Marathi share Devanagari. Never guess Hindi merely because
    # Devanagari is present: ask the configured provider to classify the text.
    prompt = (
        "Identify the primary language of this Indian text. Choose exactly one label: "
        "English, Hindi, or Marathi. Distinguish Hindi from Marathi by vocabulary and "
        "grammar, not by script (both commonly use Devanagari). If mixed, choose the "
        "dominant language. Return only the single label.\n\nTEXT:\n" + sample
    )
    detected = ask_model(prompt, "English").strip().strip(" .").strip("\"'").lower()
    mapping = {"english": "English", "hindi": "Hindi", "marathi": "Marathi"}
    if detected not in mapping:
        raise HTTPException(503, "Could not reliably identify whether the Devanagari document is Hindi or Marathi. Select the source language manually and retry.")
    return mapping[detected]


def _process_scan_translation(data: bytes, filename: str, mime: str, source_language: str, target_language: str, progress_callback=None):
    """Run server-side OCR/text extraction and configured-provider translation in a worker thread."""
    def progress(message):
        if progress_callback:
            progress_callback(message)
    if target_language not in {"English", "Hindi", "Marathi"}:
        raise HTTPException(400, "Choose English, Hindi or Marathi.")
    if source_language not in {"Auto-detect", "English", "Hindi", "Marathi"}:
        raise HTTPException(400, "Choose Auto-detect, English, Hindi or Marathi as the source language.")
    if not data or len(data) > 15 * 1024 * 1024:
        raise HTTPException(413, "Choose a file up to 15 MB.")
    name = (filename or "document").lower()
    is_image = name.endswith((".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp")) or (mime or "").lower().startswith("image/")
    try:
        progress("Extracting text from the document (OCR)…")
        import pytesseract
        from PIL import Image, ImageOps, ImageEnhance, ImageFilter
        def text_quality(text):
            import re
            words = re.findall(r"[A-Za-z\u0900-\u097F]{2,}", text.lower())
            if not words:
                return -100000
            from collections import Counter
            counts = Counter(words)
            repeated_word_penalty = sum(n - 2 for n in counts.values() if n > 2)
            repeated_phrase_penalty = sum(1 for _ in re.finditer(r"\b(\w+\s+\w+\s+\w+)\b(?:\s+\1\b)+", text.lower()))
            alpha = sum(ch.isalpha() for ch in text)
            visible = sum(not ch.isspace() for ch in text)
            digit_ratio = sum(ch.isdigit() for ch in text) / max(1, visible)
            unique_ratio = len(counts) / max(1, len(words))
            return (alpha * 2 + len(words) * 8 + unique_ratio * 300
                    - repeated_word_penalty * 18 - repeated_phrase_penalty * 120
                    - digit_ratio * 500)
        def clean_ocr_text(text):
            # Remove common phone/browser status-bar artefacts from screenshots
            # before translation; retain meaningful headings and list items.
            import re
            kept = []
            for raw_line in text.splitlines():
                line = raw_line.strip()
                if not line:
                    continue
                if re.fullmatch(r"(?:\d{1,2}:\d{2}|\d{1,2}%|[|=»{}_—–-]+)", line):
                    continue
                if re.search(r"\b(?:5G|4G|LTE|VoLTE|Wi-?Fi)\b", line, re.I) and len(line.split()) < 8:
                    continue
                if re.search(r"\b(?:reply to chatgpt|copy edited text|copy original ocr|scan & translate|battery)\b", line, re.I):
                    continue
                words = re.findall(r"[A-Za-z\u0900-\u097F]{2,}", line)
                if len(words) == 0:
                    continue
                if len(words) == 1 and len(words[0]) < 4:
                    continue
                kept.append(line)
            return "\n".join(kept).strip()

        def ocr_quality(text):
            # Prefer readable document text, not phone chrome or isolated OCR fragments.
            cleaned = clean_ocr_text(text)
            return text_quality(cleaned) - max(0, len(text) - len(cleaned)) * 2
        def ocr_image(image):
            image = ImageOps.exif_transpose(image).convert("RGB")
            image = ImageOps.grayscale(image)
            image = ImageOps.autocontrast(image)
            if image.width < 1600:
                scale = min(2.0, 1600 / max(1, image.width))
                image = image.resize((int(image.width * scale), int(image.height * scale)), Image.Resampling.LANCZOS)
            image = ImageEnhance.Contrast(image).enhance(1.5)
            image = image.filter(ImageFilter.SHARPEN)
            if source_language == "Hindi":
                languages = ["hin", "hin+eng"]
            elif source_language == "Marathi":
                languages = ["mar", "mar+eng"]
            elif source_language == "English":
                languages = ["eng"]
            else:
                languages = ["eng", "hin+eng", "mar+eng", "eng+hin+mar"]
            candidates = []
            for lang in languages:
                for psm in (6, 11):
                    try:
                        result = pytesseract.image_to_string(image, lang=lang, config=f"--oem 1 --psm {psm}").strip()
                        candidates.append((ocr_quality(result), result))
                    except Exception as exc:
                        print(f"OCR candidate {lang}/psm{psm} failed: {type(exc).__name__}: {str(exc)[:160]}", flush=True)
            best = max(candidates, key=lambda item: item[0])[1] if candidates else ""
            return clean_ocr_text(best)
        if is_image:
            image = Image.open(io.BytesIO(data)).convert("RGB")
            original = ocr_image(image)
        elif name.endswith(".pdf") or mime == "application/pdf":
            import re
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(data))
            text_pages = [p.extract_text() or "" for p in reader.pages]
            extracted = "\n\n".join(text_pages).strip()
            # PDFs with embedded/custom fonts can return non-empty but corrupted text.
            # Do not trust "non-empty" extraction alone: OCR the pages when the text
            # contains heavy repetition or very low lexical diversity.
            extracted_words = re.findall(r"[A-Za-z\u0900-\u097F]{2,}", extracted.lower())
            extracted_unique = len(set(extracted_words)) / max(1, len(extracted_words))
            repeated_words = len(extracted_words) - len(set(extracted_words))
            needs_ocr = (not extracted or len(extracted_words) < 12
                         or (len(extracted_words) > 30 and extracted_unique < 0.48)
                         or (len(extracted_words) > 30 and repeated_words > len(extracted_words) * 0.42))
            original = extracted
            if needs_ocr:
                progress("PDF text layer looks unreliable. Re-reading pages with OCR…")
                import fitz
                pdf = fitz.open(stream=data, filetype="pdf")
                pages = []
                if len(pdf) > 25:
                    raise HTTPException(413, "Scanned PDF is over 25 pages. Split it into smaller files for faster processing.")
                for page_number, page in enumerate(pdf, start=1):
                    progress(f"OCR reading PDF page {page_number} of {len(pdf)}…")
                    pix = page.get_pixmap(matrix=fitz.Matrix(2.0, 2.0), alpha=False)
                    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
                    pages.append(ocr_image(img))
                ocr_text = "\n\n".join(pages).strip()
                if text_quality(ocr_text) > text_quality(extracted):
                    original = ocr_text
        elif name.endswith(".docx") or "wordprocessingml.document" in mime:
            from docx import Document
            doc = Document(io.BytesIO(data))
            chunks = [p.text for p in doc.paragraphs if p.text.strip()]
            for table in doc.tables:
                for row in table.rows:
                    chunks.append(" | ".join(cell.text for cell in row.cells))
            original = "\n".join(chunks).strip()
        elif name.endswith((".txt", ".md")) or mime.startswith("text/"):
            original = data.decode("utf-8-sig", errors="replace").strip()
        else:
            raise HTTPException(415, "Supported files: JPG, PNG, WEBP, text-based or scanned PDF, DOCX, TXT and MD.")
        if not original:
            raise HTTPException(422, "No readable text found. Check image quality and selected OCR language.")
        # Fail fast on visibly corrupted extraction instead of feeding garbage into MT.
        import re
        quality_words = re.findall(r"[A-Za-z\u0900-\u097F]{2,}", original.lower())
        if len(quality_words) >= 20:
            from collections import Counter
            word_counts = Counter(quality_words)
            repeated_ratio = sum(max(0, n - 1) for n in word_counts.values()) / len(quality_words)
            unique_ratio = len(word_counts) / len(quality_words)
            suspicious_markers = sum(original.lower().count(x) for x in ("longname", "longdayname", "indian nationality", "xxxxxxxx"))
            if repeated_ratio > 0.48 or (unique_ratio < 0.24 and len(quality_words) > 40) or suspicious_markers >= 3:
                raise HTTPException(
                    422,
                    "Text extraction quality is too low to translate safely. The PDF may have a broken text layer or poor scan. "
                    "Please upload a clearer scan or select the document's actual source language; no translation was generated."
                )
        elif len(original.strip()) < 25:
            raise HTTPException(422, "Too little readable text was extracted. Please upload a clearer scan.")
        original = original[:20000]
        progress(f"Text extraction complete ({len(original):,} characters). Preparing translation model…")
        # Use the configured hosted AI provider for document translation.
        # The previous in-process Transformers/OPUS-MT model downloads and loads
        # hundreds of MB into the web container. Railway logs showed the container
        # being KILLED while scan jobs were running, which erased the in-memory job
        # registry and caused the client to report "Could not check translation status".
        # Keep OCR local, but run translation through the configured API provider.
        if source_language in {"English", "Hindi", "Marathi"}:
            detected_source = source_language
        else:
            detected_source = _detect_source_language(original)
        if detected_source == target_language:
            raise HTTPException(
                400,
                f"The document is already in {detected_source}. Choose a different target language."
            )
        translated_parts = []
        paragraphs = [p.strip() for p in original.splitlines() if p.strip()]
        chunks = []
        current = ""
        for paragraph in paragraphs:
            if len(current) + len(paragraph) + 1 > 2600 and current:
                chunks.append(current)
                current = paragraph
            else:
                current = (current + "\n" + paragraph).strip()
        if current:
            chunks.append(current)
        if not chunks:
            chunks = [original]
        for index, part in enumerate(chunks, 1):
            progress(f"Translating section {index} of {len(chunks)} with the configured AI provider…")
            prompt = (
                f"Translate this document from {detected_source} into {target_language}. "
                "Return only the translation. Do not explain, summarize, add commentary, "
                "or transliterate full sentences. Preserve the meaning, headings, numbering, "
                "bullet points, names, dates and paragraph structure. Use natural, complete "
                "Indian Marathi/Hindi as requested.\n\nDOCUMENT:\n" + part
            )
            translated_part = ask_model(prompt, target_language)
            if not translated_part or not translated_part.strip():
                raise HTTPException(503, f"Translation provider returned an empty result for section {index}.")
            translated_parts.append(translated_part.strip())
        translated = "\n\n".join(translated_parts).strip()
        # Validate provider output. If the first pass looks corrupted, retry with
        # smaller chunks rather than returning numeric/repeated garbage to the user.
        import re
        def translation_quality(value):
            words = re.findall(r"[A-Za-z\u0900-\u097F]{2,}", value)
            visible = [ch for ch in value if not ch.isspace()]
            digit_ratio = sum(ch.isdigit() for ch in visible) / max(1, len(visible))
            unique_ratio = len(set(w.lower() for w in words)) / max(1, len(words))
            letters = sum(1 for ch in value if ch.isalpha())
            devanagari = sum(1 for ch in value if 0x0900 <= ord(ch) <= 0x097F and ch.isalpha())
            script_ratio = devanagari / max(1, letters)
            source_words = re.findall(r"[A-Za-z\u0900-\u097F]{2,}", original)
            output_too_short = len(original) >= 120 and len(words) < max(8, int(len(source_words) * 0.30))
            bad = (len(original) >= 40 and (
                len(words) < 5 or digit_ratio > 0.30
                or (len(words) >= 12 and (1 - unique_ratio) > 0.55)
                or output_too_short
                or (target_language in {"Hindi", "Marathi"} and script_ratio < 0.30)
            ))
            return bad, {"words": len(words), "digit_ratio": round(digit_ratio, 3),
                         "unique_ratio": round(unique_ratio, 3), "devanagari_ratio": round(script_ratio, 3)}
        bad_output, quality = translation_quality(translated)
        if bad_output:
            print(f"Provider translation failed quality checks: {quality}; attempting smaller-chunk provider retry.", flush=True)
            try:
                translated_parts = []
                for offset in range(0, len(original), 3000):
                    part = original[offset:offset + 3000]
                    prompt = (
                        f"Translate the following document text from {detected_source} into {target_language}. "
                        "Return only the translation, with no preface, explanation, markdown fences or commentary. "
                        "Preserve all headings, numbering, bullet points, names, dates and meaning. "
                        "Use natural, complete Indian Marathi/Hindi as requested; do not transliterate English "
                        "sentences or replace them with numbers. Keep the same paragraph structure.\\n\\n"
                        f"DOCUMENT TEXT:\n{part}"
                    )
                    translated_parts.append(ask_model(prompt, target_language))
                candidate = "\n\n".join(x.strip() for x in translated_parts if x and x.strip()).strip()
                fallback_bad, fallback_quality = translation_quality(candidate)
                if candidate and not fallback_bad:
                    translated = candidate
                    print(f"Configured AI translation fallback passed quality checks: {fallback_quality}", flush=True)
                else:
                    print(f"Configured AI translation fallback also failed: {fallback_quality}", flush=True)
                    raise RuntimeError("Fallback translation did not pass output-quality checks.")
            except Exception as fallback_error:
                raise HTTPException(
                    503,
                    "The translation provider produced corrupted output and a smaller-chunk retry could not produce a reliable translation. "
                    f"Details: {type(fallback_error).__name__}: {str(fallback_error)[:180]}. "
                    "Please retry later; the original OCR text remains available only in this scan session."
                )
        progress("Translation finished. Preparing editable results…")
        return {"source_language": detected_source, "target_language": target_language, "extracted_text": original, "translated_text": translated, "filename": filename, "mode": "hosted_ai"}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(502, "Document processing failed. " + str(exc)[:180])

@app.get("/api/health")
def health():
    return {
    "status": "ok",
    "product": "BharatLegal AI",
    "ai_connected": bool(os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY")),
    "provider": "Gemini" if os.getenv("GEMINI_API_KEY") else ("OpenAI" if os.getenv("OPENAI_API_KEY") else None),
    "model": os.getenv("GEMINI_MODEL", "gemini-3.8-flash") if os.getenv("GEMINI_API_KEY") else (os.getenv("OPENAI_MODEL", "gpt-4.1-mini") if os.getenv("OPENAI_API_KEY") else None)
}

def _ecourtsindia_partner_get(path: str):
    """Server-side proxy for optional third-party court-structure data. Never expose partner tokens to browsers."""
    token = os.getenv("ECOURTSINDIA_PARTNER_API_KEY", "").strip()
    if not token:
        raise HTTPException(503, "Court directory integration is not configured. Add ECOURTSINDIA_PARTNER_API_KEY after obtaining an authorized partner account.")
    if not path.startswith("/api/partner/causelist/court-structure/"):
        raise HTTPException(400, "Unsupported court-directory request.")
    base = os.getenv("ECOURTSINDIA_API_BASE_URL", "https://webapi.ecourtsindia.com").rstrip("/")
    request = urllib.request.Request(
        base + path,
        headers={"Authorization": "Bearer " + token, "Accept": "application/json", "User-Agent": "BharatLegal-AI/0.3"}
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
        # Provider documentation currently returns arrays for court-structure routes.
        if isinstance(payload, dict) and isinstance(payload.get("data"), list):
            payload = payload["data"]
        if not isinstance(payload, list):
            raise ValueError("Unexpected court directory response shape")
        return {"data": payload, "source": "eCourtsIndia partner API (independent third-party provider)", "official_government_api": False}
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            raise HTTPException(502, "Court directory provider rejected the configured partner token. Check its validity and access permissions.")
        if exc.code == 429:
            raise HTTPException(503, "Court directory provider rate limit reached. Please retry later.")
        raise HTTPException(502, "Court directory provider returned an upstream error.")
    except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError):
        raise HTTPException(503, "Court directory provider is temporarily unavailable or returned invalid data.")


@app.get("/api/courts/structure/status")
def court_directory_status():
    return {
        "configured": bool(os.getenv("ECOURTSINDIA_PARTNER_API_KEY")),
        "provider": "eCourtsIndia partner API",
        "provider_type": "independent third-party service, not a Government of India API",
        "official_verification_url": "https://services.ecourts.gov.in/ecourtindia_v6/"
    }


@app.get("/api/courts/structure/states")
def court_directory_states():
    return _ecourtsindia_partner_get("/api/partner/causelist/court-structure/states")


@app.get("/api/courts/structure/districts")
def court_directory_districts(state: str):
    if not state or len(state) > 12 or not state.replace("-", "").isalnum():
        raise HTTPException(400, "A valid provider state code is required.")
    return _ecourtsindia_partner_get("/api/partner/causelist/court-structure/states/" + state + "/districts")


@app.get("/api/courts/structure/complexes")
def court_directory_complexes(state: str, district_code: str):
    if not state or len(state) > 12 or not state.replace("-", "").isalnum():
        raise HTTPException(400, "A valid provider state code is required.")
    if not district_code or len(district_code) > 24 or not district_code.replace("-", "").isalnum():
        raise HTTPException(400, "A valid provider district code is required.")
    path = "/api/partner/causelist/court-structure/states/" + state + "/districts/" + district_code + "/complexes"
    return _ecourtsindia_partner_get(path)


@app.get("/api/courts/structure/courts")
def court_directory_courts(state: str, district_code: str, complex_code: str):
    for value, label, limit in ((state, "state", 12), (district_code, "district", 24), (complex_code, "court-complex", 24)):
        if not value or len(value) > limit or not value.replace("-", "").isalnum():
            raise HTTPException(400, "A valid provider " + label + " code is required.")
    path = "/api/partner/causelist/court-structure/states/" + state + "/districts/" + district_code + "/complexes/" + complex_code + "/courts"
    return _ecourtsindia_partner_get(path)



# Native eCourts workspace APIs. All provider calls stay server-side; credentials never reach the browser.
def _ecourtsindia_data_get(path: str, query: dict | None = None, method: str = "GET"):
    token = os.getenv("ECOURTSINDIA_PARTNER_API_KEY", "").strip()
    if not token:
        raise HTTPException(503, "Live court data is not configured. Set the partner API key in Railway Variables.")
    allowed = (
        "/api/partner/case/",
        "/api/partner/search",
        "/api/partner/v2/search",
        "/api/partner/v2/facets/search",
        "/api/partner/causelist/",
        "/api/partner/acts/",
        "/api/partner/fir/lookup",
        "/api/partner/fir/catalog",
        "/api/partner/enums",
    )
    if not path.startswith(allowed):
        raise HTTPException(400, "Unsupported court-data request.")
    from urllib.parse import urlencode
    base = os.getenv("ECOURTSINDIA_API_BASE_URL", "https://webapi.ecourtsindia.com").rstrip("/")
    url = base + path
    if query:
        pairs = []
        for key, value in query.items():
            if value is None or value == "":
                continue
            if isinstance(value, list):
                pairs.extend((key, str(item)) for item in value if str(item))
            else:
                pairs.append((key, str(value)))
        if pairs:
            url += "?" + urlencode(pairs)
    if method not in {"GET", "POST"}:
        raise HTTPException(400, "Unsupported court-data method.")
    request = urllib.request.Request(url, data=b"" if method == "POST" else None, method=method, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/json",
        "User-Agent": "BharatLegal-AI/0.4"
    })
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            raw = response.read(12 * 1024 * 1024 + 1)
        if len(raw) > 12 * 1024 * 1024:
            raise HTTPException(502, "Court-data response exceeded the safe size limit.")
        payload = json.loads(raw.decode("utf-8"))
        if not isinstance(payload, (dict, list)):
            raise ValueError("Unexpected provider response")
        return payload
    except urllib.error.HTTPError as exc:
        # Keep upstream diagnostics actionable without exposing the bearer token or raw provider response.
        if exc.code in (401, 403):
            raise HTTPException(502, f"Court-data provider authentication failed (upstream HTTP {exc.code}). Verify that the Railway partner token is active and has API access.")
        if exc.code == 404:
            raise HTTPException(404, "No matching court record was found by the data provider.")
        if exc.code == 429:
            raise HTTPException(503, "Court-data provider rate limit reached. Retry later.")
        if 500 <= exc.code <= 599:
            raise HTTPException(503, f"Court-data provider is temporarily unavailable (upstream HTTP {exc.code}). Retry later.")
        raise HTTPException(502, f"Court-data provider rejected this request (upstream HTTP {exc.code}). Check the selected court filters and provider API documentation.")
    except urllib.error.URLError:
        raise HTTPException(503, "Court-data provider is temporarily unavailable.")
    except (ValueError, json.JSONDecodeError):
        raise HTTPException(502, "Court-data provider returned invalid data.")


@app.get("/api/courts/provider-health")
def court_provider_health():
    """Check partner-token connectivity using the provider's documented, free enums endpoint."""
    try:
        payload = _ecourtsindia_data_get("/api/partner/enums")
        meta = payload.get("meta", {}) if isinstance(payload, dict) else {}
        return {
            "ok": True,
            "provider": "eCourtsIndia partner API (independent third-party provider)",
            "check": "authenticated enums endpoint",
            "request_id": meta.get("request_id") if isinstance(meta, dict) else None,
        }
    except HTTPException as exc:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "ok": False,
                "provider": "eCourtsIndia partner API (independent third-party provider)",
                "check": "authenticated enums endpoint",
                "detail": exc.detail,
            },
        )


@app.get("/api/courts/data-status")
def court_data_status():
    return {
        "configured": bool(os.getenv("ECOURTSINDIA_PARTNER_API_KEY", "").strip()),
        "provider": "eCourtsIndia partner API",
        "provider_type": "Independent third-party data provider; not a Government of India API",
        "available_modules": ["case-detail", "case-search", "judgment-search", "cause-list", "available-dates", "court-structure", "order-ai", "njdg-official-dashboard-embed"],
        "official_portal": "https://services.ecourts.gov.in/ecourtindia_v6/"
    }


@app.get("/api/courts/acts/search")
def court_acts_search(q: str, state: str = "", limit: int = 20):
    """Search statutory provisions. The upstream provider charges per search request."""
    q = q.strip()
    if not q or len(q) > 200:
        raise HTTPException(422, "Enter a search term up to 200 characters.")
    if state and (len(state) > 12 or not state.replace("-", "").isalnum()):
        raise HTTPException(422, "Invalid state code.")
    limit = max(1, min(limit, 50))
    params = {"q": q, "limit": limit, "state": state or None}
    return _ecourtsindia_data_get("/api/partner/acts/search", params)


@app.get("/api/courts/acts/section/{act_key:path}/{number}")
def court_act_section(act_key: str, number: str, unit: str = "s"):
    """Fetch one provision; provider billing applies per distinct section returned."""
    import re
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,12}/[A-Za-z0-9_-]{1,24}(?:/[A-Za-z0-9_-]{1,24})?", act_key):
        raise HTTPException(422, "Invalid Act citation key.")
    if not re.fullmatch(r"[A-Za-z0-9()./-]{1,32}", number):
        raise HTTPException(422, "Invalid section / rule number.")
    if unit not in {"s", "a", "r", "o", "sch", "para", "hsn", "slab", "doc"}:
        raise HTTPException(422, "Unsupported provision type.")
    from urllib.parse import quote
    path = "/api/partner/acts/" + quote(act_key, safe="/") + "/sections/" + quote(number, safe="")
    return _ecourtsindia_data_get(path, {"unit": unit})


@app.get("/api/courts/case/{cnr}")
def court_case_detail(cnr: str):
    import re
    cnr = cnr.strip().upper()
    if not re.fullmatch(r"[A-Z]{4}[0-9]{12}", cnr):
        raise HTTPException(422, "Enter a valid 16-character CNR (4 letters followed by 12 digits).")
    return _ecourtsindia_data_get("/api/partner/case/" + cnr)


@app.get("/api/courts/case/{cnr}/provisions")
def court_case_provisions(cnr: str):
    """Retrieve detailed statutory provisions cited in a case; provider may bill per distinct section."""
    import re
    cnr = cnr.strip().upper()
    if not re.fullmatch(r"[A-Z]{4}[0-9]{12}", cnr):
        raise HTTPException(422, "Enter a valid 16-character CNR.")
    return _ecourtsindia_data_get("/api/partner/case/" + cnr + "/provisions")


@app.post("/api/courts/case/{cnr}/refresh")
def court_case_refresh(cnr: str):
    """Queue an explicitly requested provider refresh; this may consume partner API credits."""
    import re
    cnr = cnr.strip().upper()
    if not re.fullmatch(r"[A-Z]{4}[0-9]{12}", cnr):
        raise HTTPException(422, "Enter a valid 16-character CNR.")
    return _ecourtsindia_data_get("/api/partner/case/" + cnr + "/refresh", method="POST")


@app.get("/api/courts/search")
def court_case_search(
    query: str = "",
    litigant: str = "",
    advocate: str = "",
    judge: str = "",
    state: str = "",
    case_status: str = "",
    page: int = 1,
    page_size: int = 20,
):
    if not any((query.strip(), litigant.strip(), advocate.strip(), judge.strip())):
        raise HTTPException(422, "Enter a search term, litigant, advocate or judge.")
    if len(query) > 180 or len(litigant) > 120 or len(advocate) > 120 or len(judge) > 120:
        raise HTTPException(422, "Search terms are too long.")
    page = max(1, min(page, 10000))
    page_size = max(1, min(page_size, 50))
    params = {"query": query.strip(), "litigants": litigant.strip(), "advocates": advocate.strip(),
              "judges": judge.strip(), "caseStatus": case_status.strip().upper() or None,
              "page": page, "pageSize": page_size}
    if state:
        params["stateCodes"] = state[:12]
    return _ecourtsindia_data_get("/api/partner/search", params)


@app.get("/api/police-fir/provider/catalog")
def police_fir_provider_catalog(request: Request):
    """Return the partner FIR location catalogue, cached for one hour."""
    import time
    cached = getattr(request.app.state, "fir_catalog_cache", None)
    now = time.monotonic()
    if cached and now - cached["cached_at"] < 3600:
        return {**cached["payload"], "cache": "hit"}
    payload = _ecourtsindia_data_get("/api/partner/fir/catalog")
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), dict):
        raise HTTPException(502, "FIR provider returned an unexpected catalogue response.")
    request.app.state.fir_catalog_cache = {"cached_at": now, "payload": payload}
    return {**payload, "cache": "miss"}


@app.get("/api/police-fir/provider/lookup")
def police_fir_provider_lookup(
    state: str = "MH",
    fir_number: str = "",
    year: int = 0,
    station: str = "",
    station_code: str = "",
    district: str = "",
):
    """Free FIR availability lookup through the configured third-party partner API."""
    import re
    state = state.strip().upper()
    fir_number = fir_number.strip()
    station = station.strip()
    station_code = station_code.strip()
    district = district.strip()
    if not re.fullmatch(r"[A-Z]{2,3}", state):
        raise HTTPException(422, "Enter a valid state code, such as MH.")
    if not fir_number or len(fir_number) > 40 or not re.fullmatch(r"[A-Za-z0-9()/ .-]+", fir_number):
        raise HTTPException(422, "Enter a valid FIR number.")
    if year and not 1900 <= year <= 2100:
        raise HTTPException(422, "Enter a valid four-digit FIR year.")
    # The partner requires year unless the printed FIR number itself carries a four-digit year.
    if not year and not re.search(r"(?:19|20|21)\d{2}", fir_number):
        raise HTTPException(422, "FIR year is required unless the printed FIR number includes its four-digit year.")
    if bool(station) == bool(station_code):
        raise HTTPException(422, "Provide exactly one police station name or station code.")
    if station and (len(station) > 120 or not district or len(district) > 80):
        raise HTTPException(422, "Station-name lookup requires a district; keep both within the allowed length.")
    if station_code and not re.fullmatch(r"[A-Za-z0-9_-]{2,32}", station_code):
        raise HTTPException(422, "Invalid police station code.")
    params = {"state": state, "firNumber": fir_number, "year": year or None,
              "station": station or None, "stationCode": station_code or None,
              "district": district or None}
    result = _ecourtsindia_data_get("/api/partner/fir/lookup", params)
    if not isinstance(result, dict) or not isinstance(result.get("data"), dict):
        raise HTTPException(502, "FIR lookup provider returned an unexpected response shape.")
    status = str(result["data"].get("status", "")).upper()
    if not status:
        raise HTTPException(502, "FIR lookup provider response did not include an availability status.")
    return {
        "provider": "eCourtsIndia (independent, non-government data provider)",
        "lookup_cost": "free",
        "status": status,
        "result": result,
        "notice": "Availability is reported by an independent non-government provider. It is not a police-certified copy, a complete FIR search, or a finding of guilt."
    }


@app.get("/api/courts/advanced-search")
def court_advanced_search(
    search_type: str,
    party_name: str = "",
    case_type: str = "",
    case_number: str = "",
    year: int = 0,
    advocate_name: str = "",
    bar_code: str = "",
    court_code: str = "",
    state: str = "",
    district_code: str = "",
    case_status: str = "BOTH",
    page: int = 1,
    page_size: int = 20,
):
    """eCourtsIndia partner Case Search v2 adapter for supported case searches."""
    import re
    kind = search_type.strip().lower()
    if kind not in {"party", "case_number", "advocate", "fir"}:
        raise HTTPException(422, "Unsupported search type.")
    if case_status.upper() not in {"PENDING", "DISPOSED", "BOTH"}:
        raise HTTPException(422, "Choose Pending, Disposed or Both.")
    if year and not 1900 <= year <= 2100:
        raise HTTPException(422, "Enter a valid four-digit year.")
    if court_code and not re.fullmatch(r"[A-Za-z0-9_-]{2,32}", court_code):
        raise HTTPException(422, "Invalid court code.")
    params = {"page": max(1, min(page, 10000)), "pageSize": max(1, min(page_size, 50))}
    if court_code: params["courtCodes"] = court_code
    if state: params["stateCodes"] = state[:12]
    if district_code: params["districtCodes"] = district_code[:24]
    if year: params["filingYears"] = str(year)
    if case_status.upper() != "BOTH": params["caseStatuses"] = case_status.upper()
    if kind == "party":
        value = party_name.strip()
        if len(value) < 3 or len(value) > 120:
            raise HTTPException(422, "Enter a party name between 3 and 120 characters.")
        params["litigants"] = value
    elif kind == "case_number":
        if not case_number.strip() or not year:
            raise HTTPException(422, "Case number and year are required.")
        params["caseNumbers"] = case_number.strip()[:80]
        if case_type.strip(): params["caseTypes"] = case_type.strip()[:40]
    elif kind == "advocate":
        if advocate_name.strip():
            if len(advocate_name.strip()) < 3: raise HTTPException(422, "Enter at least three characters for advocate name.")
            params["advocates"] = advocate_name.strip()[:120]
        elif bar_code.strip():
            # The documented partner search has advocate-name filtering, not a Bar Registration Number filter.
            raise HTTPException(501, "Bar registration number search is not exposed in the documented partner API. Advocate-name search is available.")
        else:
            raise HTTPException(422, "Enter an advocate name.")
    else:
        # FIR search is available in the official eCourts user interface, but no FIR-number search
        # filter is documented in the connected partner Case Search API. Never approximate it.
        raise HTTPException(501, "FIR-number search is not currently exposed by the connected partner API. This search is not simulated.")
    return _ecourtsindia_data_get("/api/partner/v2/search", params)


@app.get("/api/courts/judgments/search")
def court_judgment_search(
    query: str = "",
    litigant: str = "",
    judge: str = "",
    advocate: str = "",
    page: int = 1,
    page_size: int = 20,
):
    """Search provider-indexed records that are marked as having judgments."""
    if not any((query.strip(), litigant.strip(), judge.strip(), advocate.strip())):
        raise HTTPException(422, "Enter a judgment keyword, party, judge or advocate.")
    if any(len(value) > limit for value, limit in (
        (query, 180), (litigant, 120), (judge, 120), (advocate, 120)
    )):
        raise HTTPException(422, "Judgment search terms are too long.")
    page = max(1, min(page, 10000))
    page_size = max(1, min(page_size, 50))
    params = {
        "query": query.strip() or None,
        "litigants": litigant.strip() or None,
        "judges": judge.strip() or None,
        "advocates": advocate.strip() or None,
        "hasJudgments": "true",
        "page": page,
        "pageSize": page_size,
    }
    # Use the provider's recommended v2 search endpoint. Its filter names are
    # unchanged from v1; pageSize is the documented pagination parameter.
    payload = _ecourtsindia_data_get("/api/partner/v2/search", params)
    if not isinstance(payload, dict):
        raise HTTPException(502, "The judgment search provider returned an unexpected response.")
    data = payload.get("data")
    if not isinstance(data, dict) or not isinstance(data.get("results"), list):
        raise HTTPException(502, "The judgment search response did not contain the expected results structure.")
    results = data["results"]
    # Keep only records explicitly marked as containing judgments. Do not
    # silently treat malformed rows or an unknown response as zero results.
    filtered = []
    for row in results:
        if not isinstance(row, dict):
            continue
        try:
            judgment_count = int(row.get("judgmentCount") or 0)
        except (TypeError, ValueError):
            judgment_count = 0
        if row.get("hasJudgments") is True or judgment_count > 0:
            filtered.append(row)
    return {
        "data": {
            "results": filtered,
            "totalHits": data.get("totalHits", len(filtered)),
            "page": data.get("page", page),
            "pageSize": data.get("pageSize", page_size),
            "facetMode": data.get("facetMode"),
            "returned": len(filtered),
        },
        "meta": payload.get("meta", {}),
        "source": "eCourtsIndia partner API",
        "official_government_api": False,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "provider_request_id": (
            payload.get("meta", {}).get("request_id")
            if isinstance(payload.get("meta"), dict) else None
        ),
        "verification_status": "not_independently_verified",
        "notice": "Search index results are not certified copies. Verify every judgment and citation against the official court record.",
    }


@app.get("/api/courts/causelist")
def court_cause_list(
    query: str = "",
    date: str = "",
    state: str = "",
    district_code: str = "",
    complex_code: str = "",
    court: str = "",
    court_no: str = "",
    judge: str = "",
    advocate: str = "",
    litigant: str = "",
    list_type: str = "",
    offset: int = 0,
    limit: int = 50,
):
    from datetime import date as date_type
    if date:
        try:
            date_type.fromisoformat(date)
        except ValueError:
            raise HTTPException(422, "Enter the cause-list date in YYYY-MM-DD format.")
    normalized_list_type = list_type.strip().upper()
    if normalized_list_type and normalized_list_type not in {"CIVIL", "CRIMINAL"}:
        raise HTTPException(422, "Choose Civil or Criminal, or leave list type as All.")
    if len(query) > 180 or len(judge) > 120 or len(advocate) > 120 or len(litigant) > 120:
        raise HTTPException(422, "Cause-list search terms are too long.")
    # Normalize pagination at the API boundary to prevent invalid or unbounded pages.
    offset = max(0, min(offset, 100000))
    limit = max(1, min(limit, 200))
    params = {"q": query.strip(), "date": date or None, "state": state or None,
              "districtCode": district_code or None, "courtComplexCode": complex_code or None,
              "court": court or None, "courtNo": court_no or None, "judge": judge or None,
              "advocate": advocate or None, "litigant": litigant or None,
              "listType": normalized_list_type or None, "offset": offset,
              "limit": limit, "includeCourtroom": "true"}
    if not any(params.get(k) for k in ("q", "date", "state", "districtCode", "courtComplexCode", "court", "courtNo", "judge", "advocate", "litigant")):
        raise HTTPException(422, "Choose a date, court or enter a search term.")
    return _ecourtsindia_data_get("/api/partner/causelist/search", params)


@app.get("/api/courts/available-dates")
def court_available_dates(state: str = "", district_code: str = "", complex_code: str = "", court: str = "", court_no: str = ""):
    params = {"state": state or None, "districtCode": district_code or None,
              "courtComplexCode": complex_code or None, "court": court or None, "courtNo": court_no or None}
    if not any(params.values()):
        raise HTTPException(422, "Select at least one court-location filter.")
    return _ecourtsindia_data_get("/api/partner/causelist/available-dates", params)


@app.get("/api/courts/search-capabilities")
def court_search_capabilities():
    return _ecourtsindia_data_get("/api/partner/search/capabilities")


@app.get("/api/courts/enums")
def court_enums():
    return _ecourtsindia_data_get("/api/partner/enums")


@app.get("/api/courts/case/{cnr}/order-ai/{filename}")
def court_order_ai(cnr: str, filename: str):
    import re
    cnr = cnr.strip().upper()
    if not re.fullmatch(r"[A-Z]{4}[0-9]{12}", cnr):
        raise HTTPException(422, "Invalid CNR.")
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,100}\.pdf", filename):
        raise HTTPException(422, "Invalid order filename.")
    return _ecourtsindia_data_get("/api/partner/case/" + cnr + "/order-ai/" + filename)


@app.get("/api/courts/case/{cnr}/order-md/{filename}")
def court_order_markdown(cnr: str, filename: str, signed: bool = True):
    """Return provider-extracted order text and PDF metadata; do not expose the PDF base64 in UI."""
    import re
    cnr = cnr.strip().upper()
    if not re.fullmatch(r"[A-Z]{4}[0-9]{12}", cnr):
        raise HTTPException(422, "Invalid CNR.")
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,100}\.pdf", filename):
        raise HTTPException(422, "Invalid order filename.")
    return _ecourtsindia_data_get(
        "/api/partner/case/" + cnr + "/order-md/" + filename,
        {"signed": "true" if signed else "false"},
    )


@app.get("/api/draft/requirements")
def draft_requirements(document_type: str, jurisdiction: str):
    """Return a drafting intake checklist, not a statement of prescribed court forms or local filing rules."""
    if not jurisdiction.strip():
        raise HTTPException(400, "Select a State, Union Territory or central jurisdiction.")
    common = [
        {"id": "parties", "label": "Full legal names and roles of all parties", "required_for_draft": True},
        {"id": "addresses", "label": "Current addresses for correspondence / service", "required_for_draft": True},
        {"id": "facts_dates", "label": "Chronology of material events with dates", "required_for_draft": True},
        {"id": "relief", "label": "Specific relief, response or outcome requested", "required_for_draft": True},
        {"id": "documents", "label": "Supporting documents and annexures (or state none)", "required_for_draft": False},
        {"id": "forum", "label": "Proposed court, tribunal or authority, if known", "required_for_draft": False},
    ]
    specific = {
        "Legal notice": ["Legal basis and relevant contract / transaction", "Breach or grievance and demand", "Time allowed for compliance (verify before use)"],
        "Reply to legal notice": ["Date and complete copy of notice", "Point-by-point response and admissions / denials", "Documents supporting the response"],
        "Affidavit": ["Deponent identity and capacity", "Facts within personal knowledge versus information / belief", "Place and date of affirmation; attestation requirements to verify"],
        "Application / representation": ["Name of receiving authority", "Relevant application / reference number", "Administrative decision or action requested"],
        "Commercial agreement": ["Commercial scope and deliverables", "Consideration, payment and tax terms", "Term, termination, liability and dispute resolution"],
        "Memorandum of understanding": ["Purpose and binding / non-binding intent", "Roles, milestones and contributions", "Duration, exit and dispute resolution"],
        "Petition / pleading outline": ["Cause of action / legal grounds", "Territorial and subject-matter jurisdiction facts", "Limitation chronology and interim relief, if any"],
        "Written submissions outline": ["Case number and forum", "Issues for determination and pleadings relied on", "Authorities and record references (verify citations)"],
    }
    labels = specific.get(document_type, ["Purpose of the document", "Relevant legal / factual background"])
    return {
        "document_type": document_type, "jurisdiction": jurisdiction,
        "checklist": common, "document_specific": labels,
        "jurisdiction_note": f"This intake checklist is for {jurisdiction}; it is not a prescribed form or confirmation of local procedure.",
        "verification": [
            "Confirm the current official statute, state amendments, rules and notifications applicable to the selected jurisdiction.",
            "Confirm the correct court / tribunal / authority, territorial jurisdiction, limitation, court fee, format, stamping, notarisation and service rules from its official source.",
            "Do not assume local forms or deadlines from this checklist. Obtain advocate review before signing, service or filing."
        ],
        "official_portals": [
            {"name": "India Code", "url": "https://www.indiacode.nic.in/"},
            {"name": "eCourts", "url": "https://ecourts.gov.in/"},
            {"name": "e-Gazette of India", "url": "https://egazette.gov.in/"}
        ]
    }

@app.get("/api/maharashtra/sources")
def maharashtra_sources():
    """Return the curated Maharashtra legal/public-source catalogue. Not an indexed corpus."""
    return load_catalogue()

@app.get("/api/maharashtra/sources/health")
def maharashtra_sources_health():
    """Check source website reachability only; does not crawl or ingest data."""
    catalogue = load_catalogue()
    return {"jurisdiction": catalogue["jurisdiction"], "checks": [check_source(source) for source in catalogue["sources"]]}

@app.post("/api/chat")
def chat(body: ChatRequest, request: Request):
    _require_privacy_consent(request, "ai_processing")
    if not body.message.strip():
        raise HTTPException(400, "Enter a question.")
    prompt = f"Practice area: {body.practice_area}\\nUser question: {body.message}\\n\\nFor criminal-law issues, explain that the date of alleged conduct determines whether IPC or BNS applies; ask for the date if missing. For conduct on/after 1 July 2024, analyze under BNS where applicable; for earlier conduct, consider IPC and repeal-and-savings rules. When comparing IPC 420 and IPC 406, distinguish cheating from criminal breach of trust. Map IPC 420 to BNS section 318(4) only where its ingredients are met; explicitly state that BNS section 319 is cheating by personation and is NOT the equivalent of IPC 420. Map IPC 406 to the applicable provision in BNS section 316, identifying the precise subsection only after checking the conduct and statutory text. Never list BNS 318 and 319 together as IPC 420 equivalents. Answer with: (1) concise response, (2) comparison table if useful, (3) applicable-date caveat and legal framework, (4) practical next steps, (5) uncertainties and official sources to consult. Do not fabricate citations."
    return {"answer": ask_model(prompt, body.language)}

@app.post("/api/analyze")
async def analyze(request: Request, file: UploadFile = File(...), question: str = Form("Summarise this document, identify issues, obligations, dates, risks and missing information."), language: str = Form("English"), save_record_id: str = Form(""), source_document_id: str = Form("")):
    _require_privacy_consent(request, "ai_processing")
    # Direct-call test harnesses pass FastAPI Form defaults as Form objects;
    # normalise them so omitted optional persistence fields remain disabled.
    save_record_id = save_record_id if isinstance(save_record_id, str) else ""
    source_document_id = source_document_id if isinstance(source_document_id, str) else ""
    question = (question or "").strip()
    if len(question) > 2000:
        raise HTTPException(413, "The document-analysis question must be 2,000 characters or fewer.")
    if language not in {"English", "Hindi", "Marathi"}:
        raise HTTPException(400, "Choose English, Hindi or Marathi.")
    if not question:
        question = "Summarise this document, identify issues, obligations, dates, risks and missing information."
    name = (file.filename or "document").lower()
    max_upload_bytes = 12 * 1024 * 1024
    data = await file.read(max_upload_bytes + 1)
    if len(data) > max_upload_bytes:
        raise HTTPException(413, "Maximum upload size is 12 MB.")
    fir_user = None
    if save_record_id or source_document_id:
        if not save_record_id or not source_document_id:
            raise HTTPException(422, "Both the private FIR record and source attachment are required to save a brief.")
        fir_user = _require_privacy_consent(request, "police_fir_storage")
        upload_digest = hashlib.sha256(data).hexdigest()
        with _account_db() as conn:
            _police_fir_tables(conn)
            _police_fir_document_schema(conn)
            _owned_police_fir_record(conn, fir_user["id"], save_record_id)
            source = conn.execute("""SELECT id,sha256 FROM police_fir_documents
                WHERE id=? AND record_id=? AND user_id=? AND status='active'""",
                (source_document_id, save_record_id, fir_user["id"])).fetchone()
            if not source or not hmac.compare_digest(source["sha256"], upload_digest):
                raise HTTPException(409, "The uploaded content does not match the selected private FIR attachment.")
    text = ""
    page_count = None
    ocr_metadata = {"attempted": False, "pages_processed": 0, "pages_skipped": 0, "languages": []}
    try:
        if name.endswith(".txt") or name.endswith(".md"):
            text = data.decode("utf-8", errors="replace")
        elif name.endswith(".pdf"):
            from pypdf import PdfReader
            from app.document_ocr import ocr_pdf_pages
            reader = PdfReader(io.BytesIO(data))
            page_count = len(reader.pages)
            # Bound parser work for PDFs with extreme page counts, even when the
            # upload itself is below the byte limit. Report omitted pages explicitly.
            max_pdf_pages = 200
            pages_to_extract = min(page_count, max_pdf_pages)
            extracted_pages = []
            missing_page_indexes = []
            for index in range(pages_to_extract):
                page = reader.pages[index]
                page_text = (page.extract_text() or "").strip()
                if page_text:
                    extracted_pages.append(f"[PDF page {index + 1}]\n{page_text}")
                else:
                    missing_page_indexes.append(index)
                    extracted_pages.append(f"[PDF page {index + 1}]\n[No selectable text on this page]")
            ocr_metadata = {"attempted": False, "pages_processed": 0, "pages_skipped": 0, "languages": []}
            if missing_page_indexes:
                ocr_result = ocr_pdf_pages(data, missing_page_indexes, languages="eng+hin+mar")
                ocr_metadata = ocr_result["metadata"]
                for page_index, page_text in ocr_result["pages"].items():
                    extracted_pages[page_index] = f"[PDF page {page_index + 1} - OCR]\n{page_text or '[OCR found no readable text]'}"
            text = "\n".join(extracted_pages)
        elif name.endswith(".docx"):
            from docx import Document
            doc = Document(io.BytesIO(data))
            text = "\n".join(
                f"[DOCX paragraph {index + 1}] {paragraph.text}"
                for index, paragraph in enumerate(doc.paragraphs) if paragraph.text.strip()
            )
        else:
            raise HTTPException(415, "Supported formats: PDF, DOCX, TXT and MD.")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(422, f"Could not read document: {str(exc)[:180]}")
    if not text.strip():
        raise HTTPException(422, "No readable text could be extracted. For scanned PDFs, check OCR runtime support and installed language packs.")
    original_characters = len(text)
    was_truncated = original_characters > 60000
    text = text[:60000]
    prompt = f"""User's requested analysis: {question}

DOCUMENT TEXT (may be incomplete; page/paragraph labels are extraction locations, not legal citations):
{text}

Return a structured document review with these sections:\n1. Document identity: document type, document date, issuing authority or author, court/tribunal, case number and jurisdiction.\n2. Parties and roles: each named party, stated role, and source page/paragraph.\n3. Important dates and deadlines: date, what it relates to, any stated trigger or deadline, and source page/paragraph. Do not calculate a deadline unless the triggering date and applicable period are both explicit; otherwise mark it 'Not stated / needs verification'.\n4. Obligations, rights and requested relief: responsible party, action or right, amount/currency if stated, due date or condition, and source page/paragraph.\n5. Legal references: reproduce statutory sections, rules, case citations and contract clauses exactly as written, with source page/paragraph. Do not claim a cited provision is current, applicable or correctly interpreted unless independently verified.\n6. Evidence and disputed assertions: distinguish document statements, allegations, admissions, denials and supporting references.\n7. Missing, inconsistent or unreadable information: identify the gap and its source location where possible.\n8. Review notes: concise risks and practical questions for a qualified lawyer to verify.\n\nFor every extracted item, include a source page or paragraph label. If no source location is available, say so. Use 'Not stated' for absent fields; never fill gaps by inference. Separate verbatim document facts from allegations and your interpretation. Flag OCR uncertainty and truncated input. Quote only short snippets when useful. Never infer guilt, invent legal provisions or authorities, or present an allegation as an established fact. This is an extraction aid, not a legal opinion."""
    analysis_result = ask_model(prompt, language)
    saved_brief_id = None
    if save_record_id and source_document_id and fir_user:
        with _account_db() as conn:
            saved_brief_id = secrets.token_urlsafe(18)
            now = datetime.now(timezone.utc).isoformat()
            brief_metadata = {
                "filename": file.filename, "characters_reviewed": len(text),
                "source_page_count": page_count,
                "pages_extracted": min(page_count, 200) if page_count is not None else None,
                "pages_omitted": max(0, page_count - 200) if page_count is not None else 0,
                "ocr": ocr_metadata, "extraction_truncated": was_truncated,
                "language": language
            }
            _lock_police_fir_for_write(conn,fir_user["id"],save_record_id)
            conn.execute("""CREATE TABLE IF NOT EXISTS police_fir_briefs(
                id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                record_id TEXT NOT NULL, source_document_id TEXT NOT NULL,
                analysis TEXT NOT NULL, metadata TEXT NOT NULL, created_at TEXT NOT NULL)""")
            conn.execute("""CREATE INDEX IF NOT EXISTS idx_police_fir_briefs_owner
                ON police_fir_briefs(user_id,record_id,created_at)""")
            conn.execute("""INSERT INTO police_fir_briefs
                (id,user_id,record_id,source_document_id,analysis,metadata,created_at)
                VALUES(?,?,?,?,?,?,?)""",
                (saved_brief_id,fir_user["id"],save_record_id,source_document_id,
                 analysis_result,json.dumps(brief_metadata,ensure_ascii=False),now))
            conn.execute("""INSERT INTO police_fir_document_audit
                (document_id,user_id,record_id,action,created_at) VALUES(?,?,?,?,?)""",
                (source_document_id,fir_user["id"],save_record_id,"brief_generated",now))
    return {
        "filename": file.filename,
        "characters_reviewed": len(text),
        "source_page_count": page_count,
        "pages_extracted": min(page_count, 200) if page_count is not None else None,
        "pages_omitted": max(0, page_count - 200) if page_count is not None else 0,
        "ocr": ocr_metadata,
        "extraction_truncated": was_truncated,
        "analysis": analysis_result,
        "saved_brief_id": saved_brief_id,
        "saved_to_private_fir": bool(saved_brief_id),
    }

@app.post("/api/draft")
def draft(body: DraftRequest, request: Request):
    _require_privacy_consent(request, "ai_processing")
    facts = (body.facts or "").strip()
    jurisdiction = (body.jurisdiction or "").strip()
    if not facts:
        raise HTTPException(400, "Provide the facts and drafting instructions.")
    if not jurisdiction:
        raise HTTPException(400, "Select the State, Union Territory or India-wide jurisdiction.")
    if len(facts) > 60000:
        raise HTTPException(413, "Drafting instructions are too long. Please keep them under 60,000 characters.")
    if body.language not in {"English", "Hindi", "Marathi"}:
        raise HTTPException(400, "Choose English, Hindi or Marathi.")
    allowed_particulars = {
        "court", "place", "district", "taluka", "police_station", "court_level",
        "local_language", "applicant", "respondent", "applicant_address",
        "respondent_address", "event_date", "document_date", "filing_date",
        "case_number", "advocate", "relief", "annexures", "other"
    }
    clean_particulars = {}
    for key, value in (body.particulars or {}).items():
        if key in allowed_particulars and isinstance(value, str) and value.strip():
            if len(value) > 3000:
                raise HTTPException(413, f"The {key.replace('_', ' ')} particular is too long.")
            clean_particulars[key] = value.strip()
    document_type_guidance = {
        "Legal notice": "DOCUMENT STRUCTURE: identify sender and recipient; state the engagement/transaction and concise chronology; describe the alleged breach or grievance without overstating disputed facts; set out the requested cure or response; specify a response period only if supplied or independently verified; reserve rights without making unsupported threats; list enclosures and service details.",
        "Reply to legal notice": "DOCUMENT STRUCTURE: identify the notice and its date; respond paragraph-by-paragraph where the notice text is available; clearly distinguish admissions, denials, lack of knowledge and requests for proof; state the recipient's factual position and supporting documents; avoid accidental admissions; reserve rights. Do not invent the notice's contents.",
        "Affidavit": "DOCUMENT STRUCTURE: title and forum placeholders; deponent identity and capacity; numbered factual paragraphs; clearly separate personal knowledge from information/belief and identify the source for the latter; verification/solemn affirmation block with place/date placeholders. Mark oath, attestation, exhibit and notarisation requirements for local verification; do not claim an affidavit is validly sworn.",
        "Application / representation": "DOCUMENT STRUCTURE: addressee/authority; applicant identity and reference number; concise background and chronology; specific grounds or grievance; numbered requests/prayer; list enclosures; date/place/signature and acknowledgement placeholders. Do not imply the authority has jurisdiction unless established.",
        "Commercial agreement": "DOCUMENT STRUCTURE: parties and authority; definitions; scope/deliverables; responsibilities and timelines; consideration, invoicing and taxes; representations; confidentiality/data handling; IP ownership/licence; term, termination and consequences; liability/indemnity; force majeure; notices; governing law, jurisdiction and dispute resolution; signatures and schedules. Flag negotiated blanks and clauses needing specialist review; do not assume enforceability.",
        "Memorandum of understanding": "DOCUMENT STRUCTURE: parties and purpose; background; objectives and contributions; governance/contact persons; milestones and dependencies; costs/resources; confidentiality and IP; duration, amendment and exit; dispute handling; signatures. Explicitly identify which clauses are intended to bind and which are non-binding; do not decide that status without the parties' instructions.",
        "Petition / pleading outline": "DOCUMENT STRUCTURE: forum and jurisdiction placeholders; parties and descriptions; material facts in numbered chronological paragraphs; cause of action/legal grounds; limitation chronology; jurisdiction facts; interim relief if requested; final prayer; list of documents/annexures; verification/affidavit placeholders. Do not assert maintainability, limitation or a prescribed format as settled without verified facts and current rules.",
        "Written submissions outline": "DOCUMENT STRUCTURE: court/tribunal and case number; appearances/party represented; brief procedural and factual background; issues for determination; submissions issue-by-issue tied to pleadings and record references; authorities only when supplied or verified; relief/prayer. Mark every missing record page, case citation or proposition for counsel verification."
    }
    drafting_guidance = document_type_guidance.get(
        body.document_type,
        "DOCUMENT STRUCTURE: use a clear title, parties, purpose, material facts, requested outcome, supporting-document list, signature/date placeholders and a missing-information checklist. Tailor the structure to the requested document without inventing prescribed forms."
    )
    particulars_text = "\n".join(
        f"{key.replace('_', ' ').title()}: {value}"
        for key, value in clean_particulars.items()
    ) or "No additional particulars supplied."
    prompt = f"""Draft type: {body.document_type}
Jurisdiction / State / Union Territory: {jurisdiction}
Tone: {body.tone}
Initial facts and drafting instructions: {facts}

ADDITIONAL STRUCTURED PARTICULARS (preserve exactly; do not infer missing values):
{particulars_text}

{drafting_guidance}

Prepare a jurisdiction-aware working draft with clear headings and bracketed placeholders for missing details. Use the selected State/UT, district, taluka/tehsil, police station and court/forum particulars where supplied. Distinguish central law from state-specific legislation, rules and local court practice. Do not assume that a state has a particular prescribed form, fee, limitation period, court hierarchy or filing requirement unless verified from a supplied authoritative source. If the applicable local rule or form is not verified, explicitly mark it for verification and identify the relevant official authority/source to consult. For criminal matters, ask for the date of alleged conduct and apply the appropriate IPC/BNS transition caveat. Do not invent facts, statutory citations, case law, court rules or filing requirements. Preserve supplied names, dates, amounts and addresses exactly; flag inconsistencies and missing mandatory particulars instead of guessing. Do not silently resolve contradictions between initial facts and additional particulars; flag them for confirmation. Finish with (1) missing-information checklist, (2) jurisdiction and procedure verification checklist, and (3) advocate review warning. This is a working draft, not a filing-ready document."""
    return {"draft": ask_model(prompt, body.language)}

@app.post("/api/exams/lesson")
def generate_exam_lesson(body: ExamLessonRequest, request: Request):
    _require_privacy_consent(request, "ai_processing")
    allowed = {"JMFC / Civil Judge", "AIBE", "Assistant Public Prosecutor", "Government / PSU / Bank Law Officer", "UGC NET Law", "Common Legal Studies Library"}
    if body.exam not in allowed:
        raise HTTPException(400, "Unknown examination")
    language = body.language if body.language in ("English", "Hindi", "Marathi") else "English"
    prompt = f"""You are the in-house law exam educator for BharatLegal AI in India. Prepare a self-contained, useful study lesson for a law student preparing for {body.exam}.
Subject/topic: {body.subject}
Language: {language}.
Write substantive teaching material, NOT a reading list and NOT instructions to go elsewhere. Target 700-1000 words. Use clear headings:
1. What this topic covers
2. Core concepts and definitions
3. Key statutory framework and important provisions (verify accuracy; if uncertain, say so rather than inventing section numbers)
4. How the legal rule works, with 2 practical illustrations
5. Important distinctions / common exam traps
6. Exam-focused revision points
7. Five quick self-check questions with short answers.
Use current Indian law. Where relevant, explain the transition between IPC/BNS, CrPC/BNSS and Evidence Act/BSA, including commencement on 1 July 2024 and savings/transition caveats. Do not claim this is an official paper or reproduce copyrighted coaching material. Do not invent cases, citations, amendments, section numbers, syllabus claims or official notifications. Explain that state judicial-service syllabi differ and the current notification controls. Make the material understandable without clicking external links. Return plain text with headings; no JSON and no markdown table."""
    lesson = ask_model(prompt, language)
    if not lesson or len(lesson.strip()) < 250:
        raise HTTPException(502, "Study lesson could not be generated. Please retry.")
    return {"exam": body.exam, "subject": body.subject, "language": language, "lesson": lesson}
    

@app.post("/api/exams/questions")
def generate_exam_questions(body: ExamQuestionsRequest, request: Request):
    # Guest practice is permitted only after the UI collects explicit, per-use AI-processing consent.
    if not body.guest_consent:
        _require_privacy_consent(request, "ai_processing")
    allowed = {"JMFC / Civil Judge", "AIBE", "Assistant Public Prosecutor", "Government / PSU / Bank Law Officer", "UGC NET Law"}
    if body.exam not in allowed:
        raise HTTPException(400, "Unknown examination")
    jmfc_topics = {
        "Constitutional Law", "Code of Civil Procedure (CPC)",
        "Criminal Procedure — CrPC / BNSS", "Transfer of Property Act",
        "Specific Relief Act", "Limitation Act", "Maharashtra Rent Control Act",
        "Law of Contract", "Sale of Goods Act", "Partnership Act",
        "Evidence Act — BSA", "Indian Penal Code — IPC / BNS",
    }
    topic = body.topic.strip()
    if body.exam == "JMFC / Civil Judge" and topic and topic not in jmfc_topics:
        raise HTTPException(400, "Select a valid JMFC prelims topic.")
    language = body.language if body.language in ("English", "Hindi", "Marathi") else "English"
    batch = max(1, min(int(body.batch or 1), 1000000))
    prompt = f"""Create exactly 10 fresh, original, objectively answerable multiple-choice questions for Indian law exam preparation.
Exam: {body.exam}
Language: {language}
Practice batch number: {batch}. Make this batch distinct; do not repeat generic starter questions. Vary statutory interpretation and application scenarios appropriate to this examination.
Selected topic: {body.topic.strip() or "Full syllabus / mixed topics"}.
If a selected topic is supplied, every question in this batch MUST test that topic only; do not drift into other subjects. Include foundational, intermediate and application-based questions within that topic.
Use current Indian law. Account for the 1 July 2024 commencement and savings/transition rules for BNS, BNSS and BSA where relevant. Never invent section numbers, cases, legal rules or exam notifications. If a point is uncertain, choose another question.
Return ONLY valid JSON with this exact structure:
{{"questions":[{{"q":"question text","o":["option A","option B","option C","option D"],"a":0,"e":"Concise explanation establishing why the keyed answer is correct."}}]}}
Requirements: exactly 10 question objects; four plausible distinct options each; a is the zero-based index of exactly one correct option (0-3); e explains the correct legal principle and, where useful, its statutory basis. Questions must be self-contained, no duplicate questions within the batch, no "all of the above", no trick ambiguity. Write all question text, options and explanations in {language}; preserve official Act titles and section numbers accurately. These are original practice questions, not purported past-paper questions."""
    raw = ask_model(prompt, language, fast=True).strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[-1]
        if raw.endswith("```"):
            raw = raw[:-3].strip()
    try:
        data = json.loads(raw)
        qs = data.get("questions", [])
        if len(qs) != 10:
            raise ValueError("Expected 10 questions")
        for q in qs:
            if not isinstance(q.get("q"), str) or len(q.get("o", [])) != 4 or q.get("a") not in (0, 1, 2, 3) or not isinstance(q.get("e"), str):
                raise ValueError("Invalid question structure")
        # The generator prompt already requires the selected language; avoid a second model call.
        return {"exam": body.exam, "language": language, "batch": batch, "questions": qs}
    except Exception:
        raise HTTPException(502, "Could not prepare a valid 10-question batch. Please retry.")

@app.post("/api/exams/translate")
def translate_exam_content(body: ExamTranslateRequest, request: Request):
    language = body.language if body.language in ("Hindi", "Marathi") else "English"
    if language != "English":
        _require_privacy_consent(request, "ai_processing")
    if language == "English":
        return {"translation": body.payload}
    prompt = f"""Translate the complete legal exam learning content below into {language}.
Return ONLY valid JSON with exactly the same keys and structure. Translate all user-facing prose, subject names, questions, answer options, explanations, descriptions and headings. Preserve question ordering, option ordering, statutory names, Act titles, case names, abbreviations (CPC, BNS, BNSS, BSA, AIBE, JMFC), section numbers, dates and legal citations accurately. Keep the legal meaning precise; do not add or remove content. Use clear, natural Indian {language} suitable for law students. Do not translate URLs (none are expected). JSON input:
{json.dumps(body.payload, ensure_ascii=False)}
"""
    raw = ask_model(prompt, language)
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()
    try:
        translated = json.loads(cleaned)
    except Exception:
        raise HTTPException(502, "Could not parse the translation. Please retry or use English.")
    return {"translation": translated}



class MSMEComplianceRequest(BaseModel):
    district: str = Field(min_length=2, max_length=80)
    business_type: str = Field(min_length=2, max_length=100)
    workforce: str = Field(default="Not specified", max_length=60)
    business_activity: str = Field(min_length=10, max_length=3000)
    concerns: str = Field(default="", max_length=1500)
    annual_turnover: str = Field(default="", max_length=100)
    plant_investment: str = Field(default="", max_length=100)
    language: str = Field(default="English", max_length=20)


_MAHARASHTRA_DISTRICTS = {
    "Ahilyanagar", "Akola", "Amravati", "Beed", "Bhandara", "Buldhana",
    "Chandrapur", "Chhatrapati Sambhajinagar", "Dharashiv", "Dhule",
    "Gadchiroli", "Gondia", "Hingoli", "Jalgaon", "Jalna", "Kolhapur",
    "Latur", "Mumbai City", "Mumbai Suburban", "Nagpur", "Nanded",
    "Nandurbar", "Nashik", "Palghar", "Parbhani", "Pune", "Raigad",
    "Ratnagiri", "Sangli", "Satara", "Sindhudurg", "Solapur", "Thane",
    "Wardha", "Washim", "Yavatmal"
}


@app.get("/api/msme-compliance/sources")
def msme_compliance_sources():
    """Return the curated official-source register and its review date."""
    return {"as_of": "2026-12-04", "sources": MSME_COMPLIANCE_SOURCES, "note": "Official source links are starting points, not proof that a portal was queried live."}


@app.post("/api/msme-compliance/issue-map")
def msme_compliance_issue_map(body: MSMEComplianceRequest):
    """Local rule-based issue spotting; no AI provider call or profile persistence."""
    if body.district not in _MAHARASHTRA_DISTRICTS:
        raise HTTPException(422, "Select a valid Maharashtra district.")
    return {"district": body.district, **build_msme_issue_map(body.model_dump())}


@app.post("/api/msme-compliance/assessment")
def msme_compliance_assessment(body: MSMEComplianceRequest, request: Request):
    """Generate a preliminary, non-authoritative MSME legal issue map; AI processing requires consent."""
    _require_privacy_consent(request, "ai_processing")
    if body.district not in _MAHARASHTRA_DISTRICTS:
        raise HTTPException(422, "Select a valid Maharashtra district.")
    if body.language not in {"English", "Hindi", "Marathi"}:
        raise HTTPException(422, "Select English, Hindi or Marathi.")
    prompt = f"""You are BharatLegal AI's preliminary Indian MSME legal-issue spotting assistant.
Prepare an initial compliance orientation for a business. This is NOT legal advice, NOT a compliance certificate, and NOT a substitute for an advocate, chartered accountant, company secretary, labour-law professional or government authority.

BUSINESS PROFILE
District: {body.district}, Maharashtra
Business type: {body.business_type}
Workforce: {body.workforce}
Business activity and context: {body.business_activity}
Specific concerns: {body.concerns or "Not specified"}

RULE-BASED ISSUE FLAGS AND OFFICIAL SOURCE REGISTER (JSON; treat as evidence leads, not final legal conclusions):
{json.dumps(build_msme_issue_map(body.model_dump()), ensure_ascii=False)}

Use the issue flags as a starting point. For every flagged area, refer to the supplied official source title and URL as a verification starting point. Do not say the source was queried live. Do not invent details beyond the supplied source notes. Distinguish the date of this source register from the date a legal rule took effect.

OUTPUT REQUIREMENTS
Write in {body.language}. Keep the output practical and concise, in these sections:
1. Business profile understood (repeat only supplied facts; flag missing context).
2. Potential compliance areas to assess (prioritised table/list; for each explain why it may be relevant and what facts decide applicability).
3. Documents and records the business may need to organise (label as indicative, not a definitive statutory list).
4. Questions to ask the business owner before determining applicability.
5. Verification plan: identify the type of official authority/source that must be checked for each issue (for example, Maharashtra Labour Department, DISH Maharashtra / factory inspectorate, MPCB, local municipal authority, GST portal/CBIC, MCA, EPFO or ESIC, as relevant). Do not invent URLs, notifications, circular numbers, form numbers, section numbers, fees, deadlines or legal citations.
6. First 5 practical next steps, distinguishing urgent safety/worker-protection issues from routine administration.
7. Advocate / compliance professional review checklist.

STRICT ACCURACY RULES
- Do not assume a registration, licence, labour threshold, exemption, deadline or filing applies without the missing facts and current official verification.
- Do not present a generic checklist as a complete list of all legal obligations.
- Do not invent statutes, provisions, judgments, government schemes, official links or citations. If you cannot verify an exact legal provision from reliable context, say "official verification required" and name the relevant authority only.
- Distinguish central requirements from Maharashtra state and local requirements.
- Mention that rules can change and the business must verify the current position as of the date of use.
- Do not claim that BharatLegal AI has connected to a live government database or checked a live government portal.
- Never recommend evading or concealing a legal obligation.
- Use clear headings and bullets. No sales language. End with a short disclaimer.
"""
    assessment = ask_model(prompt, body.language)
    if not assessment or len(assessment.strip()) < 300:
        raise HTTPException(502, "The compliance assessment could not be generated. Please retry.")
    return {
        "district": body.district,
        "business_type": body.business_type,
        "language": body.language,
        "assessment": assessment,
        "issue_map": build_msme_issue_map(body.model_dump()),
        "status": "AI-generated preliminary assessment with rule-based issue flags and official source leads; professional review required.",
        "data_handling": "This request is not saved as a compliance file by this feature. AI processing occurs only after the account's current AI-processing consent is verified."
    }


@app.get("/", include_in_schema=False)
def workspace_home():
    # Serve the current workspace directly and prevent stale mobile/browser caches.
    return FileResponse(
        BASE / "static" / "workspace.html",
        headers={"Cache-Control": "no-store, no-cache, must-revalidate, max-age=0", "Pragma": "no-cache"},
    )

@app.get("/classic", include_in_schema=False)
def classic_workspace():
    return FileResponse(BASE / "static" / "index.html")

@app.get("/mobile", include_in_schema=False)
def mobile_redirect():
    return RedirectResponse(url="/mobile/", status_code=307)

app.include_router(newsroom_router)
app.include_router(bhashini_router)
app.include_router(matter_sharing_router)

from app.advocate_intake import build_advocate_router
app.include_router(build_advocate_router(_account_db, _current_user, _require_staff))

@app.get("/news", include_in_schema=False)
def newsroom_page():
    return FileResponse(BASE / "static" / "news.html")

@app.get("/msme-compliance", include_in_schema=False)
def msme_compliance_page():
    return FileResponse(BASE / "static" / "msme-compliance.html", headers={"Cache-Control": "no-store"})

@app.get("/compliance-calendar", include_in_schema=False)
def compliance_calendar_page():
    return FileResponse(BASE / "static" / "compliance-calendar.html", headers={"Cache-Control": "no-store"})

@app.get("/advocate-verification-desk", include_in_schema=False)
def advocate_verification_desk_page():
    return FileResponse(BASE / "static" / "advocate-verification-desk.html", headers={"Cache-Control": "no-store"})

@app.get("/advocate-network", include_in_schema=False)
def advocate_network_page():
    return FileResponse(BASE / "static" / "advocate-network.html", headers={"Cache-Control": "no-store"})

@app.get("/account", include_in_schema=False, name="account_page")
def account_page():
    return FileResponse(BASE / "static" / "account.html", headers={"Cache-Control": "no-store, private"})

@app.get("/advocate-application", include_in_schema=False, name="advocate_application_page")
def advocate_application_page(request: Request):
    try:
        _current_user(request)
    except HTTPException as exc:
        if exc.status_code == 401:
            return RedirectResponse(url="/account?next=%2Fadvocate-application", status_code=303)
        raise
    return FileResponse(BASE / "static" / "advocate-application.html", headers={"Cache-Control": "no-store, private"})

@app.get("/connect", include_in_schema=False)
def connect_page():
    """Private browser-only professional workspace preview; no public listings or referrals."""
    return FileResponse(BASE / "static" / "connect.html", headers={"Cache-Control": "no-store"})

@app.get("/connect/prepare", include_in_schema=False)
def connect_issue_preparation_page():
    """Browser-only legal issue summary and chronology preparation; no server submission."""
    return FileResponse(BASE / "static" / "connect-issue-prep.html", headers={"Cache-Control": "no-store"})

@app.get("/exams", include_in_schema=False)
def exams_page():
    return FileResponse(BASE / "static" / "exams.html")

@app.get("/scanner", include_in_schema=False)
def scanner_page():
    return FileResponse(BASE / "static" / "scanner.html")

@app.get("/court-services", include_in_schema=False)
def court_services_page():
    return FileResponse(BASE / "static" / "court-services.html", headers={"Cache-Control": "no-store"})

app.mount("/", StaticFiles(directory=BASE / "static", html=True), name="static")
