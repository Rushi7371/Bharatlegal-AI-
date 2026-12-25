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
        "url": "https://bprd.mha.gov.in/uploads/pdf/Final_BNS.pdf",
        "source": "Government of India official publication",
    },
    "BNSS": {
        "title": "The Bharatiya Nagarik Suraksha Sanhita, 2023",
        "act": "Act No. 46 of 2023",
        "url": "https://bprd.mha.gov.in/uploads/pdf/Final_BNSS.pdf",
        "source": "Government of India official publication",
    },
}

def _extract_pdf_text(raw: bytes):
    """Extract text with PyMuPDF fallback for PDFs pypdf cannot parse."""
    import io
    errors = []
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
