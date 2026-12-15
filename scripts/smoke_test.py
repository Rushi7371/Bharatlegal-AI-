#!/usr/bin/env python3
"""Read-only production smoke test for BharatLegal AI public routes.

Usage:
  python scripts/smoke_test.py
  BHARATLEGAL_BASE_URL=https://example.up.railway.app python scripts/smoke_test.py

Checks public page markers plus safe storage/provider configuration diagnostics.
It does not upload documents, call paid AI APIs, or certify legal-answer quality.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

BASE = os.environ.get(
    "BHARATLEGAL_BASE_URL",
    "https://bharatlegal-ai-web-production.up.railway.app",
).rstrip("/")

CHECKS = {
    "/": (200, b"BharatLegal AI"),
    "/classic": (200, b"Legal work"),
    "/scanner": (200, b"Scan & Translate"),
    "/news": (200, b"News & Legal Updates"),
    "/exams": (200, b"Exam Academy"),
    "/api/health": (200, b'"status":"ok"'),
}

# These endpoints return deliberately limited operational metadata. Do not
# print environment values, database paths, tokens, or provider response bodies.
JSON_CHECKS = {
    "/api/system/storage-health": "storage",
    "/api/bhashini/status": "bhashini",
    "/api/courts/data-status": "courts",
}


def fetch(path: str) -> tuple[int, bytes]:
    request = urllib.request.Request(
        BASE + path,
        headers={"User-Agent": "BharatLegalAI-SmokeTest/1.1", "Cache-Control": "no-cache"},
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def main() -> int:
    failures = 0
    total = len(CHECKS) + len(JSON_CHECKS)
    print(f"BharatLegal AI smoke test: {BASE}")

    for path, (expected_status, marker) in CHECKS.items():
        try:
            status, body = fetch(path)
            status_ok = status == expected_status
            marker_ok = marker.lower() in body.lower()
            ok = status_ok and marker_ok
            print(
                f"[{'PASS' if ok else 'FAIL'}] {path} "
                f"status={status} marker={'yes' if marker_ok else 'no'}"
            )
            if not ok:
                failures += 1
        except Exception as exc:
            failures += 1
            print(f"[FAIL] {path} request error: {exc}")

    for path, kind in JSON_CHECKS.items():
        try:
            status, body = fetch(path)
            payload = json.loads(body.decode("utf-8")) if status == 200 else {}
            if kind == "storage":
                healthy = payload.get("ok") is True
                ok = status == 200 and healthy
                details = (
                    f"persistent={payload.get('database_on_persistent_volume')} "
                    f"db_exists={payload.get('database_file_exists')} "
                    f"writable={payload.get('database_directory_writable')}"
                )
            elif kind == "bhashini":
                ok = (
                    status == 200
                    and payload.get("provider") == "BHASHINI"
                    and isinstance(payload.get("configured"), bool)
                    and isinstance(payload.get("enabled"), bool)
                )
                details = (
                    f"configured={payload.get('configured')} "
                    f"enabled={payload.get('enabled')}"
                )
            else:
                ok = (
                    status == 200
                    and payload.get("provider") == "eCourtsIndia partner API"
                    and isinstance(payload.get("configured"), bool)
                )
                details = f"configured={payload.get('configured')}"
            print(f"[{'PASS' if ok else 'FAIL'}] {path} status={status} {details}")
            if not ok:
                failures += 1
        except Exception as exc:
            failures += 1
            print(f"[FAIL] {path} request/JSON error: {exc}")

    print(f"\nResult: {total - failures}/{total} checks passed.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
