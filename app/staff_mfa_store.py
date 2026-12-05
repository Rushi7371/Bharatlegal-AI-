"""SQLite persistence primitives for staff MFA.

These functions are intentionally not wired into app routes. Callers must supply an
open sqlite3 connection inside the application's transaction context. All state
transitions use conditional updates so a replay or recovery code cannot be consumed
twice by concurrent requests.
"""
import secrets
import sqlite3
import time
from datetime import datetime, timezone

from app.staff_mfa import (
    decrypt_totp_secret,
    encrypt_totp_secret,
    hash_recovery_code,
    verify_recovery_code,
    verify_totp,
)


def ensure_staff_mfa_schema(conn: sqlite3.Connection) -> None:
    conn.executescript("""
      CREATE TABLE IF NOT EXISTS staff_mfa (
        user_id TEXT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
        encrypted_secret BLOB NOT NULL,
        status TEXT NOT NULL CHECK(status IN ('pending','enabled')),
        created_at TEXT NOT NULL,
        expires_at INTEGER NOT NULL,
        confirmed_at TEXT,
        last_counter INTEGER,
        failed_attempts INTEGER NOT NULL DEFAULT 0,
        locked_until INTEGER
      );
      CREATE TABLE IF NOT EXISTS staff_mfa_recovery_codes (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        salt_hex TEXT NOT NULL,
        digest_hex TEXT NOT NULL,
        created_at TEXT NOT NULL,
        consumed_at TEXT
      );
      CREATE INDEX IF NOT EXISTS idx_staff_mfa_recovery_user
        ON staff_mfa_recovery_codes(user_id, consumed_at);
      CREATE TABLE IF NOT EXISTS staff_mfa_audit (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        event TEXT NOT NULL,
        created_at TEXT NOT NULL
      );
      CREATE TRIGGER IF NOT EXISTS staff_mfa_audit_no_update
        BEFORE UPDATE ON staff_mfa_audit
        BEGIN SELECT RAISE(ABORT, 'staff MFA audit is append-only'); END;
      CREATE TRIGGER IF NOT EXISTS staff_mfa_audit_no_delete
        BEFORE DELETE ON staff_mfa_audit
        BEGIN SELECT RAISE(ABORT, 'staff MFA audit is append-only'); END;
    """)


def _begin_immediate(conn: sqlite3.Connection) -> None:
    """Acquire SQLite's write reservation before read/verify/write state transitions."""
    if not conn.in_transaction:
        conn.execute("BEGIN IMMEDIATE")


def _audit(conn: sqlite3.Connection, user_id: str, event: str) -> None:
    conn.execute(
        "INSERT INTO staff_mfa_audit(user_id,event,created_at) VALUES(?,?,?)",
        (user_id, event, datetime.now(timezone.utc).isoformat()),
    )


def store_pending_enrollment(conn: sqlite3.Connection, user_id: str, secret: str,
                             encryption_key: str | bytes, *, now: int | None = None,
                             ttl_seconds: int = 600) -> None:
    _begin_immediate(conn)
    if ttl_seconds < 60 or ttl_seconds > 1800:
        raise ValueError("Pending MFA enrollment lifetime must be 1–30 minutes.")
    current = int(time.time() if now is None else now)
    existing = conn.execute(
        "SELECT status FROM staff_mfa WHERE user_id=?", (user_id,)
    ).fetchone()
    if existing and existing["status"] == "enabled":
        raise ValueError("Enabled MFA cannot be replaced through enrollment; use the audited reset workflow.")
    encrypted = encrypt_totp_secret(secret, encryption_key)
    conn.execute("""
      INSERT INTO staff_mfa(user_id,encrypted_secret,status,created_at,expires_at,
                            confirmed_at,last_counter,failed_attempts,locked_until)
      VALUES(?,?,'pending',?,?,NULL,NULL,0,NULL)
      ON CONFLICT(user_id) DO UPDATE SET
        encrypted_secret=excluded.encrypted_secret,status='pending',
        created_at=excluded.created_at,expires_at=excluded.expires_at,
        confirmed_at=NULL,last_counter=NULL,failed_attempts=0,locked_until=NULL
    """, (user_id, encrypted, datetime.now(timezone.utc).isoformat(), current + ttl_seconds))
    conn.execute("DELETE FROM staff_mfa_recovery_codes WHERE user_id=?", (user_id,))
    _audit(conn, user_id, "enrollment_started")


def confirm_enrollment(conn: sqlite3.Connection, user_id: str, code: str,
                       encryption_key: str | bytes, *, now: int | None = None) -> bool:
    _begin_immediate(conn)
    current = int(time.time() if now is None else now)
    row = conn.execute(
        "SELECT status,expires_at,encrypted_secret,failed_attempts,locked_until FROM staff_mfa WHERE user_id=?", (user_id,)
    ).fetchone()
    if (not row or row["status"] != "pending" or row["expires_at"] <= current
            or row["locked_until"] and row["locked_until"] > current):
        _audit(conn, user_id, "enrollment_confirmation_rejected")
        return False
    try:
        secret = decrypt_totp_secret(bytes(row["encrypted_secret"]), encryption_key)
    except ValueError:
        _audit(conn, user_id, "enrollment_secret_decryption_failed")
        return False
    counter = verify_totp(secret, code, now=current, window=1)
    if counter is None:
        conn.execute("""
          UPDATE staff_mfa
          SET failed_attempts=failed_attempts+1,
              locked_until=CASE WHEN failed_attempts+1>=10 THEN ? ELSE locked_until END
          WHERE user_id=? AND status='pending'
            AND (locked_until IS NULL OR locked_until<=?)
        """, (current + 900, user_id, current))
        _audit(conn, user_id, "enrollment_confirmation_rejected")
        return False
    changed = conn.execute("""
      UPDATE staff_mfa SET status='enabled',confirmed_at=?,last_counter=?,
        failed_attempts=0,locked_until=NULL
      WHERE user_id=? AND status='pending' AND expires_at>?
    """, (datetime.now(timezone.utc).isoformat(), counter, user_id, current)).rowcount
    if changed != 1:
        return False
    _audit(conn, user_id, "enrollment_confirmed")
    return True


def replace_recovery_codes(conn: sqlite3.Connection, user_id: str,
                           codes: list[str]) -> None:
    _begin_immediate(conn)
    if len(codes) < 5 or len(codes) > 20 or len(set(codes)) != len(codes):
        raise ValueError("Provide 5–20 unique recovery codes.")
    row = conn.execute("SELECT status FROM staff_mfa WHERE user_id=?", (user_id,)).fetchone()
    if not row or row["status"] != "enabled":
        raise ValueError("MFA must be enabled before recovery codes are stored.")
    now = datetime.now(timezone.utc).isoformat()
    conn.execute("DELETE FROM staff_mfa_recovery_codes WHERE user_id=?", (user_id,))
    for code in codes:
        salt, digest = hash_recovery_code(code)
        conn.execute("""
          INSERT INTO staff_mfa_recovery_codes(id,user_id,salt_hex,digest_hex,created_at)
          VALUES(?,?,?,?,?)
        """, (secrets.token_urlsafe(18), user_id, salt, digest, now))
    _audit(conn, user_id, "recovery_codes_regenerated")


def consume_recovery_code(conn: sqlite3.Connection, user_id: str,
                          supplied_code: str) -> bool:
    _begin_immediate(conn)
    rows = conn.execute("""
      SELECT id,salt_hex,digest_hex FROM staff_mfa_recovery_codes
      WHERE user_id=? AND consumed_at IS NULL
    """, (user_id,)).fetchall()
    for row in rows:
        if verify_recovery_code(supplied_code, row["salt_hex"], row["digest_hex"]):
            now = datetime.now(timezone.utc).isoformat()
            changed = conn.execute("""
              UPDATE staff_mfa_recovery_codes SET consumed_at=?
              WHERE id=? AND user_id=? AND consumed_at IS NULL
            """, (now, row["id"], user_id)).rowcount
            if changed == 1:
                _audit(conn, user_id, "recovery_code_used")
                return True
            return False
    _audit(conn, user_id, "recovery_code_rejected")
    return False


def accept_totp_counter(conn: sqlite3.Connection, user_id: str, code: str,
                        encryption_key: str | bytes, *, now: int | None = None,
                        window: int = 1) -> bool:
    _begin_immediate(conn)
    current = int(time.time() if now is None else now)
    row = conn.execute("""
      SELECT status,last_counter,failed_attempts,locked_until,expires_at,encrypted_secret
      FROM staff_mfa WHERE user_id=?
    """, (user_id,)).fetchone()
    if not row or row["status"] != "enabled" or row["locked_until"] and row["locked_until"] > current:
        _audit(conn, user_id, "totp_rejected")
        return False
    try:
        secret = decrypt_totp_secret(bytes(row["encrypted_secret"]), encryption_key)
    except ValueError:
        _audit(conn, user_id, "totp_secret_decryption_failed")
        return False
    counter = verify_totp(secret, code, now=current, window=window,
                          last_counter=row["last_counter"])
    if counter is None:
        conn.execute("""
          UPDATE staff_mfa
          SET failed_attempts=failed_attempts+1,
              locked_until=CASE WHEN failed_attempts+1>=10 THEN ? ELSE locked_until END
          WHERE user_id=? AND status='enabled'
            AND (locked_until IS NULL OR locked_until<=?)
        """, (current + 900, user_id, current))
        _audit(conn, user_id, "totp_rejected")
        return False
    changed = conn.execute("""
      UPDATE staff_mfa SET last_counter=?,failed_attempts=0,locked_until=NULL
      WHERE user_id=? AND status='enabled'
        AND (last_counter IS NULL OR last_counter < ?)
        AND (locked_until IS NULL OR locked_until <= ?)
    """, (counter, user_id, counter, current)).rowcount
    if changed != 1:
        _audit(conn, user_id, "totp_replay_rejected")
        return False
    _audit(conn, user_id, "totp_accepted")
    return True


def mfa_status(conn: sqlite3.Connection, user_id: str, *, now: int | None = None) -> dict:
    current = int(time.time() if now is None else now)
    row = conn.execute(
        "SELECT status,created_at,confirmed_at,expires_at FROM staff_mfa WHERE user_id=?",
        (user_id,),
    ).fetchone()
    if not row:
        return {"enabled": False, "pending": False}
    return {
        "enabled": row["status"] == "enabled",
        "pending": row["status"] == "pending" and row["expires_at"] > current,
        "created_at": row["created_at"],
        "confirmed_at": row["confirmed_at"],
    }
