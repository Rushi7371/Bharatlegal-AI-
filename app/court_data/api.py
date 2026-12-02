"""Factory for an authenticated PostgreSQL-backed court-data API router.

Not mounted in production. The caller must supply the application's
authentication/authorization policy and a dedicated read-only DB connection.
"""
from __future__ import annotations

from typing import Any, Callable

from fastapi import APIRouter, HTTPException, Query, Request

from .coverage import get_coverage_summary\nfrom .search import search_cases, search_documents


def create_court_data_router(
    connection_factory: Callable[[], Any],
    authorize: Callable[[Request], bool],
) -> APIRouter:
    if not callable(connection_factory):
        raise TypeError("connection_factory must be callable")
    if not callable(authorize):
        raise TypeError("an authorization callback is required")

    def require_authorized(request: Request) -> None:
        try:
            allowed = authorize(request)
        except Exception as exc:
            raise HTTPException(status_code=503, detail="Court-data authorization is unavailable.") from exc
        if allowed is not True:
            raise HTTPException(status_code=401, detail="Authentication and court-data access are required.")

    router = APIRouter(prefix="/api/court-data", tags=["court-data"])

    @router.get("/cases/search")
    def case_search(request: Request, q: str = Query(..., min_length=1, max_length=120),
                    limit: int = Query(20, ge=1, le=100)):
        require_authorized(request)
        try:
            results = search_cases(connection_factory, q, limit)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except Exception as exc:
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
    def document_search(request: Request, q: str = Query(..., min_length=1, max_length=500),
                        limit: int = Query(20, ge=1, le=100)):
        require_authorized(request)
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


    @router.get("/coverage")
    def coverage(request: Request):
        """Return aggregate index coverage; never exposes unapproved record counts."""
        require_authorized(request)
        try:
            return get_coverage_summary(connection_factory)
        except Exception as exc:
            raise HTTPException(
                status_code=503,
                detail="Court-data coverage is temporarily unavailable.",
            ) from exc

    return router
