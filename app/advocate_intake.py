"""Private, encrypted advocate intake with MFA-gated human review.

No public profiles, rankings, referrals, bookings, lead sales or payments are provided.
Evidence files are deliberately not accepted by this first server-side intake release.
"""
import json
import os
import secrets
from datetime import datetime, timezone

from cryptography.fernet import Fernet, InvalidToken
from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field, field_validator


NOTICE_VERSION = "2026-12-v1"
ALLOWED_DECISIONS = {
    "needs_information",
    "verified_for_limited_purpose",
    "rejected",
    "suspended",
    "expired",
}


class AdvocateApplicationInput(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    state_bar_council: str = Field(min_length=2, max_length=140)
    enrolment_number: str = Field(min_length=2, max_length=80)
    enrolment_year: int = Field(ge=1950, le=2100)
    practice_state: str = Field(min_length=2, max_length=80)
    practice_city: str = Field(min_length=2, max_length=100)
    practice_areas: list[str] = Field(min_length=1, max_length=8)
    languages: list[str] = Field(min_length=1, max_length=8)
    consent: bool
    notice_version: str = Field(min_length=1, max_length=40)

    @field_validator("practice_areas", "languages")
    @classmethod
    def validate_labels(cls, values):
        cleaned = [value.strip() for value in values if isinstance(value, str)]
        if not cleaned or len(cleaned) > 8 or any(not value or len(value) > 60 for value in cleaned):
            raise ValueError("Provide between 1 and 8 valid entries.")
        return list(dict.fromkeys(cleaned))


class AdvocateReviewDecision(BaseModel):
    decision: str = Field(min_length=3, max_length=40)
    note: str = Field(min_length=8, max_length=1200)
    source_authority: str = Field(default="", max_length=180)
    source_method: str = Field(default="", max_length=300)
    source_reference: str = Field(default="", max_length=300)

    @field_validator("decision")
    @classmethod
    def validate_decision(cls, value):
        if value not in ALLOWED_DECISIONS:
            raise ValueError("Unsupported review decision.")
        return value


def _advocate_cipher():
    key = os.getenv("BHARATLEGAL_ADVOCATE_DATA_ENCRYPTION_KEY", "").strip()
    if not key:
        raise HTTPException(
            503,
            "Private advocate applications are not enabled: the dedicated encryption key is not configured.",
        )
    try:
        return Fernet(key.encode("ascii"))
    except (ValueError, UnicodeEncodeError):
        raise HTTPException(503, "Private advocate application encryption is misconfigured.")


def build_advocate_router(account_db, current_user, require_staff):
    router = APIRouter()

    def ensure_schema(conn):
        conn.executescript("""
          CREATE TABLE IF NOT EXISTS advocate_applications (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
            encrypted_payload BLOB,
            key_version TEXT NOT NULL DEFAULT 'fernet-v1',
            status TEXT NOT NULL CHECK(status IN (
              'pending','needs_information','verified_for_limited_purpose',
              'rejected','suspended','expired','withdrawn'
            )),
            notice_version TEXT NOT NULL,
            consent_at TEXT NOT NULL,
            reviewer_user_id TEXT,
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
            metadata_json TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL
          );
          CREATE INDEX IF NOT EXISTS idx_advocate_application_audit
            ON advocate_application_audit(application_id, id);
          CREATE TRIGGER IF NOT EXISTS advocate_application_audit_no_update
            BEFORE UPDATE ON advocate_application_audit
            BEGIN SELECT RAISE(ABORT, 'advocate audit is append-only'); END;
          CREATE TRIGGER IF NOT EXISTS advocate_application_audit_no_delete
            BEFORE DELETE ON advocate_application_audit
            BEGIN SELECT RAISE(ABORT, 'advocate audit is append-only'); END;
        """)

    def audit(conn, application_id, actor_id, action, metadata=None):
        conn.execute(
            """INSERT INTO advocate_application_audit
               (application_id,actor_user_id,action,metadata_json,created_at)
               VALUES(?,?,?,?,?)""",
            (
                application_id,
                actor_id,
                action,
                json.dumps(metadata or {}, separators=(",", ":")),
                datetime.now(timezone.utc).isoformat(),
            ),
        )

    def decrypt_payload(cipher, row):
        if not row["encrypted_payload"]:
            return None
        try:
            return json.loads(cipher.decrypt(bytes(row["encrypted_payload"])).decode("utf-8"))
        except (InvalidToken, ValueError, TypeError, UnicodeDecodeError):
            raise HTTPException(
                503,
                "Application data cannot be decrypted. Restore the matching encryption key from approved escrow.",
            )

    @router.post("/api/advocate/applications")
    def submit_application(body: AdvocateApplicationInput, request: Request, response: Response):
        user = current_user(request)
        if body.consent is not True or body.notice_version != NOTICE_VERSION:
            raise HTTPException(422, "Review and accept the current private application notice.")
        if body.enrolment_year > datetime.now(timezone.utc).year:
            raise HTTPException(422, "Enrolment year cannot be in the future.")
        cipher = _advocate_cipher()
        payload = {
            "full_name": body.full_name.strip(),
            "state_bar_council": body.state_bar_council.strip(),
            "enrolment_number": body.enrolment_number.strip(),
            "enrolment_year": body.enrolment_year,
            "practice_state": body.practice_state.strip(),
            "practice_city": body.practice_city.strip(),
            "practice_areas": body.practice_areas,
            "languages": body.languages,
        }
        encrypted = cipher.encrypt(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
        now = datetime.now(timezone.utc).isoformat()
        application_id = secrets.token_urlsafe(24)
        response.headers["Cache-Control"] = "no-store, private"
        response.headers["Pragma"] = "no-cache"
        with account_db() as conn:
            ensure_schema(conn)
            existing = conn.execute(
                "SELECT id,status FROM advocate_applications WHERE user_id=?", (user["id"],)
            ).fetchone()
            if existing and existing["status"] != "withdrawn":
                raise HTTPException(409, "An application already exists. Use the status or withdrawal options.")
            if existing:
                conn.execute(
                    """UPDATE advocate_applications SET id=?,encrypted_payload=?,status='pending',
                       notice_version=?,consent_at=?,reviewer_user_id=NULL,updated_at=? WHERE user_id=?""",
                    (application_id, encrypted, NOTICE_VERSION, now, now, user["id"]),
                )
            else:
                conn.execute(
                    """INSERT INTO advocate_applications
                       (id,user_id,encrypted_payload,status,notice_version,consent_at,created_at,updated_at)
                       VALUES(?,?,?,'pending',?,?,?,?)""",
                    (application_id, user["id"], encrypted, NOTICE_VERSION, now, now, now),
                )
            audit(conn, application_id, user["id"], "application_submitted", {"notice_version": NOTICE_VERSION})
        return {
            "ok": True,
            "application_id": application_id,
            "status": "pending",
            "message": "Received for private review. Submission is not independent verification or approval.",
        }

    @router.get("/api/advocate/applications/me")
    def my_application(request: Request, response: Response):
        user = current_user(request)
        response.headers["Cache-Control"] = "no-store, private"
        response.headers["Pragma"] = "no-cache"
        with account_db() as conn:
            ensure_schema(conn)
            row = conn.execute(
                """SELECT id,status,notice_version,consent_at,created_at,updated_at
                   FROM advocate_applications WHERE user_id=?""",
                (user["id"],),
            ).fetchone()
        return {"application": dict(row) if row else None}

    @router.post("/api/advocate/applications/me/withdraw")
    def withdraw_application(request: Request, response: Response):
        user = current_user(request)
        now = datetime.now(timezone.utc).isoformat()
        response.headers["Cache-Control"] = "no-store, private"
        with account_db() as conn:
            ensure_schema(conn)
            row = conn.execute(
                "SELECT id,status FROM advocate_applications WHERE user_id=?", (user["id"],)
            ).fetchone()
            if not row or row["status"] == "withdrawn":
                raise HTTPException(404, "No active application was found.")
            conn.execute(
                """UPDATE advocate_applications SET encrypted_payload=NULL,status='withdrawn',
                   updated_at=? WHERE id=? AND user_id=?""",
                (now, row["id"], user["id"]),
            )
            audit(conn, row["id"], user["id"], "application_withdrawn")
        return {"ok": True, "status": "withdrawn", "message": "Application details were removed from the active application record."}

    @router.get("/api/advocate/staff/applications")
    def staff_queue(request: Request, response: Response, status: str = "pending", limit: int = 50):
        staff = require_staff(request)
        if status not in {"pending", "needs_information", "verified_for_limited_purpose", "rejected", "suspended", "expired", "all"}:
            raise HTTPException(422, "Invalid application status filter.")
        limit = max(1, min(limit, 100))
        cipher = _advocate_cipher()
        response.headers["Cache-Control"] = "no-store, private"
        response.headers["Pragma"] = "no-cache"
        with account_db() as conn:
            ensure_schema(conn)
            where = "" if status == "all" else "WHERE status=?"
            args = () if status == "all" else (status,)
            rows = conn.execute(
                f"""SELECT id,user_id,encrypted_payload,status,notice_version,consent_at,created_at,updated_at
                    FROM advocate_applications {where} ORDER BY created_at ASC LIMIT ?""",
                (*args, limit),
            ).fetchall()
            items = []
            for row in rows:
                payload = decrypt_payload(cipher, row)
                audit(conn, row["id"], staff["id"], "staff_queue_record_accessed")
                items.append({
                    "id": row["id"],
                    "status": row["status"],
                    "notice_version": row["notice_version"],
                    "consent_at": row["consent_at"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"],
                    "application": payload,
                })
        return {
            "count": len(items),
            "applications": items,
            "notice": "Private internal review only. Confirm the relevant enrolment status through an authoritative source; this workflow does not confer legal status.",
        }

    @router.post("/api/advocate/staff/applications/{application_id}/decision")
    def staff_decision(application_id: str, body: AdvocateReviewDecision, request: Request, response: Response):
        staff = require_staff(request)
        cipher = _advocate_cipher()
        now = datetime.now(timezone.utc).isoformat()
        response.headers["Cache-Control"] = "no-store, private"
        response.headers["Pragma"] = "no-cache"
        with account_db() as conn:
            ensure_schema(conn)
            row = conn.execute(
                "SELECT id,encrypted_payload,status FROM advocate_applications WHERE id=?",
                (application_id,),
            ).fetchone()
            if not row:
                raise HTTPException(404, "Application not found.")
            if row["status"] in {"withdrawn", "rejected", "expired"}:
                raise HTTPException(409, "This application is closed and cannot be reviewed.")
            payload = decrypt_payload(cipher, row)
            if body.decision == "verified_for_limited_purpose":
                if len(body.source_authority.strip()) < 5 or len(body.source_method.strip()) < 10 or len(body.source_reference.strip()) < 4:
                    raise HTTPException(422, "Record the authority, verification method and source reference before this limited-purpose status.")
            payload["review"] = {
                "note": body.note.strip(),
                "source_authority": body.source_authority.strip(),
                "source_method": body.source_method.strip(),
                "source_reference": body.source_reference.strip(),
                "reviewed_at": now,
                "reviewer_user_id": staff["id"],
            }
            encrypted = cipher.encrypt(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
            conn.execute(
                """UPDATE advocate_applications SET encrypted_payload=?,status=?,reviewer_user_id=?,updated_at=?
                   WHERE id=?""",
                (encrypted, body.decision, staff["id"], now, application_id),
            )
            audit(conn, application_id, staff["id"], "decision_recorded", {"decision": body.decision})
        return {
            "ok": True,
            "application_id": application_id,
            "status": body.decision,
            "message": "Internal review decision recorded. It is not a Bar Council decision or public endorsement.",
        }

    return router
