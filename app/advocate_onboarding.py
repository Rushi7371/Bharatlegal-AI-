"""Private advocate onboarding and staff verification workflow.

Applications are visible only to their applicant and authorised staff. This module
does not publish profiles, accept identity-document uploads, or enable marketplace
features. Evidence is retained as a reference for independent manual verification.
"""
import json
import re
import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field, field_validator


class AdvocateApplication(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    bar_council: str = Field(min_length=2, max_length=160)
    enrollment_number: str = Field(min_length=2, max_length=80)
    enrollment_year: int = Field(ge=1950, le=2100)
    practice_state: str = Field(min_length=2, max_length=80)
    practice_city: str = Field(min_length=2, max_length=100)
    practice_areas: list[str] = Field(min_length=1, max_length=8)
    evidence_reference: str = Field(min_length=4, max_length=300)
    declaration: bool

    @field_validator("practice_areas")
    @classmethod
    def validate_practice_areas(cls, values):
        cleaned = [value.strip() for value in values if isinstance(value, str) and value.strip()]
        if not cleaned or len(cleaned) > 8 or any(len(value) > 60 for value in cleaned):
            raise ValueError("Provide between 1 and 8 practice areas, each no longer than 60 characters.")
        return cleaned

    @field_validator("evidence_reference")
    @classmethod
    def validate_evidence_reference(cls, value):
        value = value.strip()
        if len(value) < 4 or any(ord(char) < 32 for char in value):
            raise ValueError("Provide a valid evidence reference, not an uploaded identity document.")
        return value


class ApplicationDecision(BaseModel):
    decision: str = Field(pattern="^(approved|rejected|needs_information)$")
    note: str = Field(min_length=8, max_length=1200)


def build_advocate_router(account_db, current_user, require_staff):
    router = APIRouter()

    def ensure_schema(conn):
        conn.executescript("""
          CREATE TABLE IF NOT EXISTS advocate_applications (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
            full_name TEXT NOT NULL,
            bar_council TEXT NOT NULL,
            enrollment_number TEXT NOT NULL,
            enrollment_year INTEGER NOT NULL,
            practice_state TEXT NOT NULL,
            practice_city TEXT NOT NULL,
            practice_areas_json TEXT NOT NULL,
            evidence_reference TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('pending','needs_information','approved','rejected')),
            applicant_declaration INTEGER NOT NULL,
            reviewer_user_id TEXT,
            reviewer_note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
          );
          CREATE INDEX IF NOT EXISTS idx_advocate_applications_status
            ON advocate_applications(status, created_at);
          CREATE TABLE IF NOT EXISTS advocate_application_audit (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id TEXT NOT NULL,
            actor_user_id TEXT NOT NULL,
            action TEXT NOT NULL,
            note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL
          );
        """)

    def audit(conn, application_id, actor_id, action, note=""):
        conn.execute(
            "INSERT INTO advocate_application_audit(application_id,actor_user_id,action,note,created_at) VALUES(?,?,?,?,?)",
            (application_id, actor_id, action, note, datetime.now(timezone.utc).isoformat()),
        )

    @router.post("/api/advocates/applications")
    def submit_application(body: AdvocateApplication, request: Request):
        user = current_user(request)
        if body.declaration is not True:
            raise HTTPException(422, "Confirm the advocate declaration before submitting.")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 /()._-]{1,79}", body.enrollment_number.strip()):
            raise HTTPException(422, "Enter a valid Bar Council enrollment reference.")
        now = datetime.now(timezone.utc).isoformat()
        application_id = secrets.token_urlsafe(18)
        with account_db() as conn:
            ensure_schema(conn)
            existing = conn.execute(
                "SELECT id FROM advocate_applications WHERE user_id=?", (user["id"],)
            ).fetchone()
            if existing:
                raise HTTPException(409, "An advocate application already exists for this account.")
            conn.execute("""
              INSERT INTO advocate_applications
              (id,user_id,full_name,bar_council,enrollment_number,enrollment_year,
               practice_state,practice_city,practice_areas_json,evidence_reference,
               status,applicant_declaration,created_at,updated_at)
              VALUES(?,?,?,?,?,?,?,?,?,?,'pending',1,?,?)
            """, (
                application_id, user["id"], body.full_name.strip(), body.bar_council.strip(),
                body.enrollment_number.strip(), body.enrollment_year, body.practice_state.strip(),
                body.practice_city.strip(), json.dumps(body.practice_areas),
                body.evidence_reference, now, now,
            ))
            audit(conn, application_id, user["id"], "submitted")
        return {
            "ok": True, "application_id": application_id, "status": "pending",
            "message": "Application submitted for manual staff verification. Approval is not automatic.",
        }

    @router.get("/api/advocates/applications/me")
    def my_application(request: Request):
        user = current_user(request)
        with account_db() as conn:
            ensure_schema(conn)
            row = conn.execute("""
              SELECT id,full_name,bar_council,enrollment_number,enrollment_year,
                     practice_state,practice_city,practice_areas_json,status,
                     reviewer_note,created_at,updated_at
              FROM advocate_applications WHERE user_id=?
            """, (user["id"],)).fetchone()
        if not row:
            return {"application": None}
        item = dict(row)
        item["practice_areas"] = json.loads(item.pop("practice_areas_json"))
        return {"application": item}

    @router.get("/api/advocates/staff/applications")
    def staff_application_queue(request: Request, status: str = "pending", limit: int = 50):
        staff = require_staff(request)
        if status not in {"pending", "needs_information", "approved", "rejected", "all"}:
            raise HTTPException(422, "Invalid application status filter.")
        limit = max(1, min(limit, 100))
        with account_db() as conn:
            ensure_schema(conn)
            where = "" if status == "all" else "WHERE a.status=?"
            args = () if status == "all" else (status,)
            rows = conn.execute(f"""
              SELECT a.id,a.user_id,u.email,a.full_name,a.bar_council,a.enrollment_number,
                     a.enrollment_year,a.practice_state,a.practice_city,a.practice_areas_json,
                     a.evidence_reference,a.status,a.created_at,a.updated_at
              FROM advocate_applications a JOIN users u ON u.id=a.user_id
              {where} ORDER BY a.created_at ASC LIMIT ?
            """, (*args, limit)).fetchall()
        applications = []
        for row in rows:
            item = dict(row)
            item["practice_areas"] = json.loads(item.pop("practice_areas_json"))
            applications.append(item)
        return {
            "count": len(applications), "applications": applications,
            "notice": "Private staff queue. Verify enrolment with the relevant Bar Council through an authoritative channel before approval.",
        }

    @router.post("/api/advocates/staff/applications/{application_id}/decision")
    def decide_application(application_id: str, body: ApplicationDecision, request: Request):
        staff = require_staff(request)
        note = body.note.strip()
        if len(note) < 8:
            raise HTTPException(422, "A meaningful reviewer note is required.")
        now = datetime.now(timezone.utc).isoformat()
        with account_db() as conn:
            ensure_schema(conn)
            row = conn.execute(
                "SELECT id,status FROM advocate_applications WHERE id=?", (application_id,)
            ).fetchone()
            if not row:
                raise HTTPException(404, "Advocate application not found.")
            if row["status"] in {"approved", "rejected"}:
                raise HTTPException(409, "This application is already in a terminal state.")
            new_status = body.decision
            conn.execute("""
              UPDATE advocate_applications SET status=?,reviewer_user_id=?,reviewer_note=?,updated_at=?
              WHERE id=?
            """, (new_status, staff["id"], note, now, application_id))
            audit(conn, application_id, staff["id"], "decision:" + new_status, note)
        return {
            "ok": True, "application_id": application_id, "status": new_status,
            "message": "Decision recorded. This does not create a public profile or enable marketplace features.",
        }

    @router.get("/api/advocates/staff/applications/{application_id}/audit")
    def application_audit(application_id: str, request: Request):
        staff = require_staff(request)
        with account_db() as conn:
            ensure_schema(conn)
            exists = conn.execute(
                "SELECT 1 FROM advocate_applications WHERE id=?", (application_id,)
            ).fetchone()
            if not exists:
                raise HTTPException(404, "Advocate application not found.")
            rows = conn.execute("""
              SELECT actor_user_id,action,note,created_at FROM advocate_application_audit
              WHERE application_id=? ORDER BY id ASC
            """, (application_id,)).fetchall()
        return {"application_id": application_id, "events": [dict(row) for row in rows]}

    return router
