"""Official BNS and BNSS bare-Act ingestion and source-grounded question retrieval."""
from __future__ import annotations
import hashlib, json, re, urllib.request
from pathlib import Path
from pypdf import PdfReader
from fastapi import HTTPException

BOOKS = {
    "BNS": {
        "title": "The Bharatiya Nyaya Sanhita, 2023",
        "act": "Act No. 45 of 2023",
        "url": "https://www.indiacode.nic.in/bitstream/123456789/20062/1/a202345.pdf",
        "source": "Government of India official publication",
    },
    "BNSS": {
        "title": "The Bharatiya Nagarik Suraksha Sanhita, 2023",
        "act": "Act No. 46 of 2023",
        "url": "https://www.indiacode.nic.in/bitstream/123456789/21920/1/the_bharatiya_nagarik_suraksha_sanhita%2C_2023.pdf",
        "source": "Government of India official publication",
    },
}

def _extract_pdf_text(raw: bytes):
    """Extract text with PyMuPDF fallback for PDFs pypdf cannot parse."""
    import io
    errors = []
    try:
        reader = PdfReader(io.BytesIO(raw), strict=False)
        if reader.is_encrypted:
            reader.decrypt("")
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\\n\\n".join(pages).strip()
        if len(text) >= 12000:
            return text, len(reader.pages)
        errors.append("pypdf extracted insufficient text")
    except Exception as exc:
        errors.append("pypdf " + type(exc).__name__)
    try:
        import fitz
        document = fitz.open(stream=raw, filetype="pdf")
        pages = [page.get_text("text") or "" for page in document]
        text = "\\n\\n".join(pages).strip()
        count = document.page_count
        document.close()
        if len(text) >= 12000:
            return text, count
        errors.append("PyMuPDF extracted insufficient text")
    except Exception as exc:
        errors.append("PyMuPDF " + type(exc).__name__)
    raise ValueError("PDF text extraction failed: " + ", ".join(errors))

def _schema(conn):
    conn.execute("""CREATE TABLE IF NOT EXISTS criminal_law_sources(
        code TEXT PRIMARY KEY, title TEXT NOT NULL, act TEXT NOT NULL, source_url TEXT NOT NULL,
        source_name TEXT NOT NULL, sha256 TEXT NOT NULL, page_count INTEGER NOT NULL,
        extracted_chars INTEGER NOT NULL, full_text TEXT NOT NULL, imported_at TEXT NOT NULL)""")

def _download_extract(book):
    """Prefer a valid local upload; fall back to the configured official PDF URL."""
    local_name = "Final_BNS.pdf" if book["code"] == "BNS" else "Final_BNSS.pdf"
    local_path = Path("/app/data") / local_name
    errors = []
    candidates = []
    if local_path.is_file():
        try:
            candidates.append(("persistent-volume PDF", local_path.read_bytes()))
        except Exception as exc:
            errors.append("local read " + type(exc).__name__)
    request = urllib.request.Request(
        book["url"],
        headers={"User-Agent":"Mozilla/5.0 (compatible; BharatLegalAI/1.0; +https://bharatlegal-ai-next-production.up.railway.app)",
                 "Accept":"application/pdf,application/octet-stream;q=0.9,*/*;q=0.8",
                 "Referer":"https://www.indiacode.nic.in/"})
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            candidates.append(("India Code download", response.read(18 * 1024 * 1024 + 1)))
    except Exception as exc:
        errors.append("official download " + type(exc).__name__ + " (" + str(getattr(exc, "code", "network")) + ")")
    for label, raw in candidates:
        if len(raw) > 18 * 1024 * 1024:
            errors.append(label + " exceeds 18 MB")
            continue
        if not raw.startswith(b"%PDF"):
            errors.append(label + " did not return a PDF")
            continue
        try:
            text, page_count = _extract_pdf_text(raw)
            normalized = re.sub(r"\s+", " ", text).casefold()
            if book["title"].casefold() not in normalized or len(text) < 12000:
                errors.append(label + " failed title/content verification")
                continue
            return raw, text, page_count
        except Exception as exc:
            errors.append(label + " extraction " + str(exc)[:180])
    raise HTTPException(502, "No valid extractable " + book["code"] + " PDF. " + "; ".join(errors)[:500])


def store_uploaded_pdf(code: str, raw: bytes):
    """Validate an operator-supplied official bare Act PDF and atomically stage it on persistent storage."""
    import io, os
    from fastapi import HTTPException
    if code not in BOOKS:
        raise HTTPException(422, "Unsupported criminal-law book.")
    if not raw or len(raw) > 18 * 1024 * 1024 or not raw.startswith(b"%PDF"):
        raise HTTPException(415, f"{code}: upload must be a valid PDF no larger than 18 MB.")
    try:
        text, page_count = _extract_pdf_text(raw)
    except Exception as exc:
        raise HTTPException(422, f"{code}: {str(exc)[:240]}")
    if BOOKS[code]["title"].casefold() not in re.sub(r"\s+", " ", text).casefold() or len(text) < 12000:
        raise HTTPException(422, f"{code}: PDF does not match the expected Act title or contains too little extractable text.")
    directory = Path("/app/data")
    if not directory.is_dir() or not os.access(directory, os.W_OK):
        raise HTTPException(503, "The Railway /app/data persistent volume is not mounted or is not writable.")
    destination = directory / ("Final_BNS.pdf" if code == "BNS" else "Final_BNSS.pdf")
    temporary = directory / (destination.name + ".uploading")
    try:
        temporary.write_bytes(raw)
        os.replace(temporary, destination)
    except Exception as exc:
        try: temporary.unlink(missing_ok=True)
        except Exception: pass
        raise HTTPException(500, f"{code}: could not save PDF to persistent storage ({type(exc).__name__}).")
    return {"code": code, "pages": page_count, "characters": len(text),
            "sha256": hashlib.sha256(raw).hexdigest(), "stored": True}

def ingest(db_path: str):
    from datetime import datetime, timezone
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    imported=[]
    import sqlite3
    with sqlite3.connect(db_path, timeout=30) as conn:
        conn.row_factory=sqlite3.Row
        _schema(conn)
        for code, meta in BOOKS.items():
            book={"code":code,**meta}
            existing = conn.execute("SELECT title,source_url,sha256,page_count,extracted_chars FROM criminal_law_sources WHERE code=?", (code,)).fetchone()
            if existing and existing["title"] == meta["title"] and existing["source_url"] == meta["url"] and existing["extracted_chars"] >= 12000:
                imported.append({"code":code,"title":meta["title"],"act":meta["act"],"pages":existing["page_count"],
                                 "characters":existing["extracted_chars"],"sha256":existing["sha256"],"source":meta["source"],
                                 "source_url":meta["url"],"already_imported":True})
                continue
            raw, text, pages = _download_extract(book)
            digest=hashlib.sha256(raw).hexdigest()
            now=datetime.now(timezone.utc).isoformat()
            conn.execute("""INSERT INTO criminal_law_sources
              (code,title,act,source_url,source_name,sha256,page_count,extracted_chars,full_text,imported_at)
              VALUES(?,?,?,?,?,?,?,?,?,?)
              ON CONFLICT(code) DO UPDATE SET title=excluded.title,act=excluded.act,
              source_url=excluded.source_url,source_name=excluded.source_name,sha256=excluded.sha256,
              page_count=excluded.page_count,extracted_chars=excluded.extracted_chars,
              full_text=excluded.full_text,imported_at=excluded.imported_at""",
              (code,meta["title"],meta["act"],meta["url"],meta["source"],digest,pages,len(text),text,now))
            imported.append({"code":code,"title":meta["title"],"act":meta["act"],"pages":pages,
                             "characters":len(text),"sha256":digest,"source":meta["source"],"source_url":meta["url"]})
    return {"ok":True,"books":imported,"storage":"application SQLite database","note":"Full extracted official Act text is stored in the configured BharatLegal database. Commentary and publisher-added notes are not included."}

def status(db_path: str):
    import sqlite3
    with sqlite3.connect(db_path, timeout=15) as conn:
        conn.row_factory=sqlite3.Row
        _schema(conn)
        rows=conn.execute("SELECT code,title,act,source_url,source_name,sha256,page_count,extracted_chars,imported_at FROM criminal_law_sources ORDER BY code").fetchall()
    saved={r["code"]:dict(r) for r in rows}
    return {"books":[{"code":code,"title":meta["title"],"act":meta["act"],
                      "source":meta["source"],"source_url":meta["url"],
                      "imported":code in saved,"record":saved.get(code)} for code,meta in BOOKS.items()],
            "ready":len(saved)==2,"storage":"configured BharatLegal SQLite database"}

def retrieve(db_path: str, topic: str, limit: int=6, book: str='BOTH'):
    """Return bounded source passages using lexical overlap; preserve Act section markers."""
    import sqlite3
    with sqlite3.connect(db_path, timeout=15) as conn:
        conn.row_factory=sqlite3.Row
        _schema(conn)
        rows=conn.execute("SELECT code,title,full_text FROM criminal_law_sources WHERE (?='BOTH' OR code=?) ORDER BY code",(book,book)).fetchall()
    if not rows or (book=="BOTH" and len(rows)<2):
        raise HTTPException(409,"The requested official Act text has not been imported. Use Import official books first.")
    terms=[t.casefold() for t in re.findall(r"[A-Za-z0-9]{3,}|[\u0900-\u097f]{3,}",topic)]
    passages=[]
    for row in rows:
        text=row["full_text"]
        # Retain section headings and nearby provision text. Split at statutory section labels.
        chunks=re.split(r"(?=\n\s*(?:\d{1,3}[A-Z]?\s*[.])\s+[A-Z])",text)
        for chunk in chunks:
            clean=re.sub(r"\s+"," ",chunk).strip()
            if len(clean)<100: continue
            low=clean.casefold()
            score=sum(low.count(term) for term in terms) if terms else 0
            if score:
                passages.append((score,row["code"],row["title"],clean[:2600]))
    passages.sort(key=lambda x:x[0],reverse=True)
    if not passages:
        # Fallback to beginning and chapter headings for a general mixed test.
        for row in rows:
            for chunk in re.split(r"\n(?=CHAPTER\s+[IVXLC]+)",row["full_text"])[:5]:
                clean=re.sub(r"\s+"," ",chunk).strip()
                if clean: passages.append((0,row["code"],row["title"],clean[:2200]))
    chosen=passages[:limit]
    return [{"book":code,"title":title,"passage":passage} for _,code,title,passage in chosen]
