"""Isolated API router for the synthetic court-data demonstration.

This router is intentionally NOT mounted in app.main. It never accesses the
network, official court portals, or the production database.
"""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from scripts.demo_court_data_search import search_cases

router = APIRouter(prefix="/api/court-data/demo", tags=["court-data-demo"])


@router.get("/search")
def demo_search(q: str = Query(..., min_length=1, max_length=120),
                limit: int = Query(10, ge=1, le=25)):
    """Search fictional fixtures only; response is always explicitly labelled."""
    try:
        matches = search_cases(q)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    results = [
        {
            "case_number": row.get("case_number"),
            "case_year": row.get("case_year"),
            "cnr": row.get("cnr"),
            "court_name": row.get("court_name"),
            "jurisdiction": row.get("jurisdiction"),
            "case_type": row.get("case_type"),
            "status": row.get("status"),
            "source_id": row["source"]["source_id"],
            "source_url": row["source"]["source_url"],
        }
        for row in matches[:limit]
    ]
    return {
        "mode": "synthetic_demo",
        "demo_only": True,
        "official_data": False,
        "live_search": False,
        "notice": "Fictional demonstration records only. This is not an official or live court search.",
        "query": q,
        "count": len(results),
        "results": results,
    }
