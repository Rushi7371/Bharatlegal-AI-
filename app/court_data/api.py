"""Factory for a PostgreSQL-backed court-data API router.

The router is not mounted by the production app. Call create_court_data_router
only from an explicitly configured environment with a dedicated read-only DB
role and approved source registry.
"""
from __future__ import annotations

from typing import Any, Callable

from fastapi import APIRouter, HTTPException, Query

from .search import search_cases, search_documents


def create_court_data_router(connection_factory: Callable[[], Any]) -> APIRouter:
    if not callable(connection_factory):
        raise TypeError("connection_factory must be callable")

    router = APIRouter(prefix="/api/court-data", tags=["court-data"])

    @router.get("/cases/search")
    def case_search(q: str = Query(..., min_length=1, max_length=120),
                    limit: int = Query(20, ge=1, le=100)):
        try:
            results = search_cases(connection_factory, q, limit)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except Exception as exc:
            # Do not disclose DSNs, SQL, provider details or database errors.
            raise HTTPException(status_code=503, detail="Court-data search is temporarily unavailable.") from exc
        return {
            "mode": "verified_source_index",
            "source_approval_checked": True,
            "official_data": "source-dependent; verify the linked source",
            "live_search": False,
            "notice": "Results are limited to indexed records from sources with current recorded reuse approval. Check the linked source for the latest court status.",
            "query": q,
            "count": len(results),
            "results": results,
        }

    @router.get("/documents/search")
    def document_search(q: str = Query(..., min_length=1, max_length=500),
                        limit: int = Query(20, ge=1, le=100)):
        try:
            results = search_documents(connection_factory, q, limit)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except Exception as exc:
            raise HTTPException(status_code=503, detail="Court-document search is temporarily unavailable.") from exc
        return {
            "mode": "verified_source_index",
            "source_approval_checked": True,
            "official_data": "source-dependent; verify the linked source",
            "live_search": False,
            "notice": "Results are limited to indexed documents from sources with current recorded reuse approval. Check the linked source for the authoritative document.",
            "query": q,
            "count": len(results),
            "results": results,
        }

    return router
