"""Session-bound staff MFA step-up helpers."""
import hashlib
import time


def ensure_session_mfa_column(conn):
    columns = {row["name"] for row in conn.execute("PRAGMA table_info(sessions)").fetchall()}
    if "mfa_verified_until" not in columns:
        conn.execute("ALTER TABLE sessions ADD COLUMN mfa_verified_until INTEGER")


def mark_session_mfa_verified(conn, token: str, *, now: int | None = None, ttl_seconds: int = 600) -> bool:
    if ttl_seconds < 60 or ttl_seconds > 900:
        raise ValueError("Staff MFA step-up lifetime must be 1–15 minutes.")
    current = int(time.time() if now is None else now)
    ensure_session_mfa_column(conn)
    digest = hashlib.sha256(token.encode()).hexdigest()
    changed = conn.execute(
        "UPDATE sessions SET mfa_verified_until=? WHERE token_hash=? AND expires_at>?",
        (current + ttl_seconds, digest, current),
    ).rowcount
    return changed == 1


def session_has_recent_mfa(conn, token: str, *, now: int | None = None) -> bool:
    current = int(time.time() if now is None else now)
    ensure_session_mfa_column(conn)
    digest = hashlib.sha256(token.encode()).hexdigest()
    row = conn.execute(
        "SELECT 1 FROM sessions WHERE token_hash=? AND expires_at>? AND mfa_verified_until>?",
        (digest, current, current),
    ).fetchone()
    return bool(row)
