"""Tests for per-session MFA step-up state."""
import hashlib
import sqlite3
import unittest

from app.staff_mfa_auth import mark_session_mfa_verified, session_has_recent_mfa


class StaffMfaSessionAuthTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self.conn.execute(
            "CREATE TABLE sessions(token_hash TEXT PRIMARY KEY, user_id TEXT, expires_at INTEGER, created_at TEXT)"
        )
        self.token = "session-token-one"
        self.other = "session-token-two"
        self.conn.executemany(
            "INSERT INTO sessions(token_hash,user_id,expires_at,created_at) VALUES(?,?,?,?)",
            [
                (hashlib.sha256(self.token.encode()).hexdigest(), "staff", 5000, "now"),
                (hashlib.sha256(self.other.encode()).hexdigest(), "staff", 5000, "now"),
            ],
        )

    def tearDown(self):
        self.conn.close()

    def test_step_up_is_bound_to_one_session_and_expires(self):
        self.assertTrue(mark_session_mfa_verified(self.conn, self.token, now=1000, ttl_seconds=600))
        self.assertTrue(session_has_recent_mfa(self.conn, self.token, now=1599))
        self.assertFalse(session_has_recent_mfa(self.conn, self.token, now=1600))
        self.assertFalse(session_has_recent_mfa(self.conn, self.other, now=1200))

    def test_expired_or_unknown_session_cannot_be_verified(self):
        self.assertFalse(mark_session_mfa_verified(self.conn, "missing", now=1000))
        self.assertFalse(mark_session_mfa_verified(self.conn, self.token, now=6000))
        self.assertFalse(session_has_recent_mfa(self.conn, self.token, now=6000))

    def test_step_up_lifetime_is_bounded(self):
        for ttl in (59, 901):
            with self.assertRaises(ValueError):
                mark_session_mfa_verified(self.conn, self.token, now=1000, ttl_seconds=ttl)


if __name__ == "__main__":
    unittest.main()
