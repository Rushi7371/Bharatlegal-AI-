"""Encrypted private advocate onboarding and human-review workflow.

No public profile, directory, ranking, referral, booking, messaging or payment is
created by this module. Applicant and reviewer details are encrypted at rest.
"""
import json
import os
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
    def clean_areas(cls, values):
        values = [v.strip() for v in values if isinstance(v, str) and v.strip()]
        if not values or len(values) > 8 or any(len(v) > 60 for v in values):
            raise ValueError("Provide 1–8 practice areas, each up to 60 characters.")
        return values

    @field_validator("evidence_reference")
    @classmethod
    def clean_evidence(cls, value):
        value = value.strip()
        if len(value) < 4 or any(ord(c) < 32 for c in value):
            raise ValueError("Enter a verification reference, not an identity-document upload.")
        return value


class ApplicationDecision(BaseModel):
    decision: str = Field(pattern="^(approved|rejected|needs_information)$")
    note: str = Field(min_length=8, max_length=1200)


def _cipher():
    key = os.getenv("BHARATLEGAL_DOCUMENT_ENCRYPTION_KEY", "").strip()
    if not key:
        raise HTTPException(503, "Private advocate intake is temporarily unavailable: the operator must configure the persistent document-encryption key.")
    try:
        from cryptography.fernet import Fernet
        return Fernet(key.encode("ascii"))
    except Exception:
        raise HTTPException(503, "Private advocate intake encryption is not configured with a valid Fernet key.")


def build_advocate_router(account_db, current_user, require_staff):
    router = APIRouter()

    def schema(conn):
        conn.executescript("""
          CREATE TABLE IF NOT EXISTS advocate_applications_secure (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
            status TEXT NOT NULL CHECK(status IN ('pending','needs_information','approved','rejected')),
            encrypted_payload BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            withdrawn_at TEXT
          );
          CREATE INDEX IF NOT EXISTS idx_advocate_secure_status
            ON advocate_applications_secure(status, created_at);
          CREATE TABLE IF NOT EXISTS advocate_application_audit_secure (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id TEXT NOT NULL,
            actor_user_id TEXT NOT NULL,
            action TEXT NOT NULL,
            created_at TEXT NOT NULL
          );
        """)

        columns = {row["name"] for row in conn.execute("PRAGMA table_info(advocate_applications_secure)").fetchall()}
        if "withdrawn_at" not in columns:
            conn.execute("ALTER TABLE advocate_applications_secure ADD COLUMN withdrawn_at TEXT")

    def audit(conn, app_id, actor_id, action):
        conn.execute(
            "INSERT INTO advocate_application_audit_secure(application_id,actor_user_id,action,created_at) VALUES(?,?,?,?)",
            (app_id, actor_id, action, datetime.now(timezone.utc).isoformat()),
        )

    def reviewer(request):
        # This separate operator gate must remain closed until staff MFA, reviewer
        # operations, and legal/privacy procedures have been approved for the deployment.
        if os.getenv("BHARATLEGAL_ADVOCATE_REVIEWER_WORKFLOW_ENABLED", "false").strip().lower() != "true":
            raise HTTPException(503, "Advocate review actions are disabled until staff MFA and reviewer operating controls are approved and configured.")
        return require_staff(request)

    def decode(row):
        try:
            data = json.loads(_cipher().decrypt(bytes(row["encrypted_payload"])).decode("utf-8"))
        except Exception:
            raise HTTPException(503, "An encrypted advocate record could not be read. Contact the platform administrator; do not rotate or replace the existing encryption key.")
        if row["withdrawn_at"]:
            return {"id": row["id"], "status": "withdrawn", "created_at": row["created_at"], "updated_at": row["updated_at"], "withdrawn_at": row["withdrawn_at"]}
        data.update({"id": row["id"], "status": row["status"], "created_at": row["created_at"], "updated_at": row["updated_at"]})
        return data

    @router.post("/api/advocates/applications")
    def submit(body: AdvocateApplication, request: Request):
        user = current_user(request)
        if body.declaration is not True:
            raise HTTPException(422, "Confirm the advocate declaration before submitting.")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 /()._-]{1,79}", body.enrollment_number.strip()):
            raise HTTPException(422, "Enter a valid Bar Council enrolment reference.")
        cipher = _cipher()
        now = datetime.now(timezone.utc).isoformat()
        app_id = secrets.token_urlsafe(18)
        payload = body.model_dump(exclude={"declaration"})
        encrypted = cipher.encrypt(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
        with account_db() as conn:
            schema(conn)
            existing = conn.execute("SELECT withdrawn_at FROM advocate_applications_secure WHERE user_id=?", (user["id"],)).fetchone()
            if existing:
                raise HTTPException(409, "An advocate application record already exists for this account. Contact support if a new application is needed.")
            conn.execute(
                "INSERT INTO advocate_applications_secure(id,user_id,status,encrypted_payload,created_at,updated_at) VALUES(?,?,'pending',?,?,?)",
                (app_id, user["id"], encrypted, now, now),
            )
            audit(conn, app_id, user["id"], "submitted")
        return {"ok": True, "application_id": app_id, "status": "pending", "message": "Submitted for private manual review. Submission is not verification or approval."}

    @router.get("/api/advocates/applications/me")
    def mine(request: Request):
        user = current_user(request)
        with account_db() as conn:
            schema(conn)
            row = conn.execute("SELECT * FROM advocate_applications_secure WHERE user_id=?", (user["id"],)).fetchone()
        return {"application": decode(row) if row else None}

    @router.put("/api/advocates/applications/me")
    def correct_application(body: AdvocateApplication, request: Request):
        user = current_user(request)
        if body.declaration is not True:
            raise HTTPException(422, "Confirm the advocate declaration before submitting.")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 /()._-]{1,79}", body.enrollment_number.strip()):
            raise HTTPException(422, "Enter a valid Bar Council enrolment reference.")
        cipher = _cipher()
        now = datetime.now(timezone.utc).isoformat()
        payload = body.model_dump(exclude={"declaration"})
        encrypted = cipher.encrypt(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
        with account_db() as conn:
            schema(conn)
            row = conn.execute("SELECT id,status,withdrawn_at FROM advocate_applications_secure WHERE user_id=?", (user["id"],)).fetchone()
            if not row or row["withdrawn_at"]:
                raise HTTPException(404, "No active advocate application was found.")
            if row["status"] in {"approved", "rejected"}:
                raise HTTPException(409, "A final decision has been recorded; contact support for a formal appeal or correction.")
            conn.execute("UPDATE advocate_applications_secure SET status='pending',encrypted_payload=?,updated_at=? WHERE id=?", (encrypted, now, row["id"]))
            audit(conn, row["id"], user["id"], "applicant_corrected_and_resubmitted")
        return {"ok": True, "status": "pending", "message": "Your corrected application has been resubmitted for manual review."}

    @router.delete("/api/advocates/applications/me")
    def withdraw_application(request: Request):
        user = current_user(request)
        cipher = _cipher()
        now = datetime.now(timezone.utc).isoformat()
        tombstone = cipher.encrypt(b'{"withdrawn":true}')
        with account_db() as conn:
            schema(conn)
            row = conn.execute("SELECT id,status,withdrawn_at FROM advocate_applications_secure WHERE user_id=?", (user["id"],)).fetchone()
            if not row or row["withdrawn_at"]:
                raise HTTPException(404, "No active advocate application was found.")
            if row["status"] in {"approved", "rejected"}:
                raise HTTPException(409, "A final decision has been recorded; contact support to request a privacy review.")
            conn.execute("UPDATE advocate_applications_secure SET encrypted_payload=?,withdrawn_at=?,updated_at=? WHERE id=?", (tombstone, now, now, row["id"]))
            audit(conn, row["id"], user["id"], "applicant_withdrew_and_payload_erased")
        return {"ok": True, "status": "withdrawn", "message": "Application withdrawn. The encrypted personal application payload was erased; a minimal audit tombstone remains."}

    @router.get("/api/advocates/staff/applications")
    def queue(request: Request, status: str = "pending", limit: int = 50):
        reviewer(request)
        if status not in {"pending", "needs_information", "approved", "rejected", "all"}:
            raise HTTPException(422, "Invalid application status filter.")
        limit = max(1, min(limit, 100))
        with account_db() as conn:
            schema(conn)
            where = "WHERE withdrawn_at IS NULL" if status == "all" else "WHERE status=? AND withdrawn_at IS NULL"
            args = () if status == "all" else (status,)
            rows = conn.execute(f"SELECT * FROM advocate_applications_secure {where} ORDER BY created_at ASC LIMIT ?", (*args, limit)).fetchall()
        return {"count": len(rows), "applications": [decode(row) for row in rows], "notice": "Private reviewer queue. Independently verify enrolment with the issuing Bar Council before making a decision."}

    @router.post("/api/advocates/staff/applications/{application_id}/decision")
    def decide(application_id: str, body: ApplicationDecision, request: Request):
        staff = reviewer(request)
        note = body.note.strip()
        if len(note) < 8:
            raise HTTPException(422, "A meaningful reviewer note is required.")
        cipher = _cipher()
        now = datetime.now(timezone.utc).isoformat()
        with account_db() as conn:
            schema(conn)
            row = conn.execute("SELECT * FROM advocate_applications_secure WHERE id=?", (application_id,)).fetchone()
            if not row:
                raise HTTPException(404, "Advocate application not found.")
            if row["withdrawn_at"]:
                raise HTTPException(409, "This application was withdrawn by the applicant.")
            if row["status"] in {"approved", "rejected"}:
                raise HTTPException(409, "This application already has a final decision.")
            payload = json.loads(cipher.decrypt(bytes(row["encrypted_payload"])).decode("utf-8"))
            payload["reviewer_note"] = note
            encrypted = cipher.encrypt(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
            conn.execute("UPDATE advocate_applications_secure SET status=?,encrypted_payload=?,updated_at=? WHERE id=?",
                         (body.decision, encrypted, now, application_id))
            audit(conn, application_id, staff["id"], "decision:" + body.decision)
        return {"ok": True, "status": body.decision, "message": "Decision recorded. Approval does not publish a profile or activate marketplace access."}

    @router.get("/api/advocates/staff/applications/{application_id}/audit")
    def audit_events(application_id: str, request: Request):
        reviewer(request)
        with account_db() as conn:
            schema(conn)
            if not conn.execute("SELECT 1 FROM advocate_applications_secure WHERE id=?", (application_id,)).fetchone():
                raise HTTPException(404, "Advocate application not found.")
            rows = conn.execute("SELECT actor_user_id,action,created_at FROM advocate_application_audit_secure WHERE application_id=? ORDER BY id ASC", (application_id,)).fetchall()
        return {"events": [dict(row) for row in rows]}

    return router
