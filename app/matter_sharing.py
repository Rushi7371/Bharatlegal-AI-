"""Account-scoped matter collaboration with owner-controlled sharing."""
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from datetime import datetime, timezone
import json, secrets

router = APIRouter()

class MatterShareCreate(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    role: str = Field(pattern="^(viewer|editor)$")

def _db():
    from app.main import _account_db
    return _account_db()

def _user(request):
    from app.main import _current_user
    return _current_user(request)

def ensure_schema(conn):
    conn.executescript("""
      CREATE TABLE IF NOT EXISTS matter_shares(
        id TEXT PRIMARY KEY, matter_id TEXT NOT NULL, owner_id TEXT NOT NULL,
        user_id TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('viewer','editor')),
        status TEXT NOT NULL DEFAULT 'active', created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL, UNIQUE(matter_id,user_id)
      );
      CREATE INDEX IF NOT EXISTS idx_matter_shares_user ON matter_shares(user_id,status);
      CREATE TABLE IF NOT EXISTS matter_share_audit(
        id INTEGER PRIMARY KEY AUTOINCREMENT, share_id TEXT NOT NULL,
        actor_id TEXT NOT NULL, action TEXT NOT NULL, metadata TEXT NOT NULL DEFAULT '{}',
        created_at TEXT NOT NULL
      );
      CREATE TRIGGER IF NOT EXISTS matter_share_audit_no_update BEFORE UPDATE ON matter_share_audit BEGIN SELECT RAISE(ABORT,'matter share audit is append-only'); END;
      CREATE TRIGGER IF NOT EXISTS matter_share_audit_no_delete BEFORE DELETE ON matter_share_audit BEGIN SELECT RAISE(ABORT,'matter share audit is append-only'); END;
    """)

def access(conn, user_id, matter_id):
    ensure_schema(conn)
    owner=conn.execute("SELECT user_id FROM matters WHERE id=? AND user_id=?",(matter_id,user_id)).fetchone()
    if owner: return {"owner_id":user_id,"role":"owner"}
    row=conn.execute("""SELECT s.owner_id,s.role FROM matter_shares s
      JOIN matters m ON m.id=s.matter_id AND m.user_id=s.owner_id
      WHERE s.matter_id=? AND s.user_id=? AND s.status='active'""",(matter_id,user_id)).fetchone()
    if not row: raise HTTPException(404,"Matter not found.")
    return {"owner_id":row["owner_id"],"role":row["role"]}

@router.post("/api/matters/{matter_id}/shares")
def grant_share(matter_id: str, body: MatterShareCreate, request: Request):
    user=_user(request); email=body.email.strip().lower()
    if email==user["email"].lower(): raise HTTPException(422,"You cannot share a matter with your own account.")
    now=datetime.now(timezone.utc).isoformat()
    with _db() as conn:
        ensure_schema(conn)
        if not conn.execute("SELECT 1 FROM matters WHERE id=? AND user_id=?",(matter_id,user["id"])).fetchone():
            raise HTTPException(404,"Matter not found.")
        recipient=conn.execute("SELECT id FROM users WHERE lower(email)=?",(email,)).fetchone()
        if not recipient: raise HTTPException(404,"No existing BharatLegal account matches that email.")
        share_id=secrets.token_urlsafe(18)
        conn.execute("""INSERT INTO matter_shares(id,matter_id,owner_id,user_id,role,status,created_at,updated_at)
          VALUES(?,?,?,?,?,'active',?,?) ON CONFLICT(matter_id,user_id) DO UPDATE SET
          role=excluded.role,status='active',updated_at=excluded.updated_at
          WHERE matter_shares.owner_id=excluded.owner_id""",
          (share_id,matter_id,user["id"],recipient["id"],body.role,now,now))
        row=conn.execute("SELECT id,role,status FROM matter_shares WHERE matter_id=? AND user_id=? AND owner_id=?",(matter_id,recipient["id"],user["id"])).fetchone()
        if not row: raise HTTPException(409,"A matter identifier collision prevents sharing. Contact support; no access was granted.")
        conn.execute("INSERT INTO matter_share_audit(share_id,actor_id,action,metadata,created_at) VALUES(?,?,?,?,?)",
          (row["id"],user["id"],"share_granted",json.dumps({"recipient_email":email,"role":body.role}),now))
    return {"ok":True,"share":{"id":row["id"],"role":row["role"],"status":row["status"]}}

@router.get("/api/matters/{matter_id}/shares")
def get_shares(matter_id: str, request: Request):
    user=_user(request)
    with _db() as conn:
        ensure_schema(conn)
        if not conn.execute("SELECT 1 FROM matters WHERE id=? AND user_id=?",(matter_id,user["id"])).fetchone():
            raise HTTPException(404,"Matter not found.")
        rows=conn.execute("""SELECT s.id,u.email,s.role,s.status,s.created_at,s.updated_at
          FROM matter_shares s JOIN users u ON u.id=s.user_id
          JOIN matters m ON m.id=s.matter_id AND m.user_id=s.owner_id
          WHERE s.matter_id=? AND s.owner_id=? ORDER BY s.created_at""",(matter_id,user["id"])).fetchall()
    return {"shares":[dict(r) for r in rows]}

@router.delete("/api/matters/{matter_id}/shares/{share_id}")
def revoke_share(matter_id: str, share_id: str, request: Request):
    user=_user(request); now=datetime.now(timezone.utc).isoformat()
    with _db() as conn:
        ensure_schema(conn)
        row=conn.execute("SELECT id FROM matter_shares WHERE id=? AND matter_id=? AND owner_id=?",(share_id,matter_id,user["id"])).fetchone()
        if not row: raise HTTPException(404,"Matter share not found.")
        conn.execute("UPDATE matter_shares SET status='revoked',updated_at=? WHERE id=?",(now,share_id))
        conn.execute("INSERT INTO matter_share_audit(share_id,actor_id,action,metadata,created_at) VALUES(?,?,?,?,?)",
          (share_id,user["id"],"share_revoked","{}",now))
    return {"ok":True,"status":"revoked"}

@router.get("/api/matters/{matter_id}/shares/{share_id}/audit")
def get_share_audit(matter_id: str, share_id: str, request: Request):
    user=_user(request)
    with _db() as conn:
        ensure_schema(conn)
        if not conn.execute("SELECT 1 FROM matters WHERE id=? AND user_id=?",(matter_id,user["id"])).fetchone():
            raise HTTPException(404,"Matter not found.")
        if not conn.execute("SELECT 1 FROM matter_shares WHERE id=? AND matter_id=? AND owner_id=?",(share_id,matter_id,user["id"])).fetchone():
            raise HTTPException(404,"Matter share not found.")
        rows=conn.execute("SELECT actor_id,action,metadata,created_at FROM matter_share_audit WHERE share_id=? ORDER BY id",(share_id,)).fetchall()
    return {"share_id":share_id,"events":[{"actor_id":r["actor_id"],"action":r["action"],"metadata":json.loads(r["metadata"]),"created_at":r["created_at"]} for r in rows]}
