import sqlite3
import unittest

from cryptography.fernet import Fernet

from app.staff_mfa import generate_recovery_codes, new_totp_secret, totp_at
from app.staff_mfa_store import (
    accept_totp_counter,
    confirm_enrollment,
    consume_recovery_code,
    ensure_staff_mfa_schema,
    mfa_status,
    replace_recovery_codes,
    store_pending_enrollment,
)


class StaffMFAStoreTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.execute("""
          CREATE TABLE users(
            id TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL, password_salt TEXT NOT NULL,
            created_at TEXT NOT NULL
          )
        """)
        self.conn.execute(
            "INSERT INTO users VALUES('staff-1','staff@example.com','x','x','2026-01-01')"
        )
        ensure_staff_mfa_schema(self.conn)
        self.key = Fernet.generate_key()
        self.secret = new_totp_secret()

    def tearDown(self):
        self.conn.close()

    def test_pending_enrollment_expires_and_is_not_enabled(self):
        store_pending_enrollment(self.conn, "staff-1", self.secret, self.key,
                                 now=1000, ttl_seconds=600)
        status = mfa_status(self.conn, "staff-1", now=1000)
        self.assertFalse(status["enabled"])
        self.assertTrue(status["pending"])
        self.assertFalse(confirm_enrollment(
            self.conn, "staff-1", totp_at(self.secret, 1000), self.key, now=1600
        ))

    def test_confirm_enrollment_and_accept_totp_once(self):
        now = 1_700_000_000
        store_pending_enrollment(self.conn, "staff-1", self.secret, self.key, now=now)
        code = totp_at(self.secret, now)
        self.assertTrue(confirm_enrollment(self.conn, "staff-1", code, self.key, now=now))
        self.assertTrue(mfa_status(self.conn, "staff-1")["enabled"])
        self.assertFalse(accept_totp_counter(self.conn, "staff-1", code, self.key, now=now))
        next_now = now + 30
        next_code = totp_at(self.secret, next_now)
        self.assertTrue(accept_totp_counter(
            self.conn, "staff-1", next_code, self.key, now=next_now, window=0
        ))
        self.assertFalse(accept_totp_counter(
            self.conn, "staff-1", next_code, self.key, now=next_now, window=0
        ))

    def test_enrollment_cannot_replace_enabled_mfa_or_delete_recovery_codes(self):
        now = 1_700_000_000
        store_pending_enrollment(self.conn, "staff-1", self.secret, self.key, now=now)
        self.assertTrue(confirm_enrollment(
            self.conn, "staff-1", totp_at(self.secret, now), self.key, now=now
        ))
        codes = generate_recovery_codes()
        replace_recovery_codes(self.conn, "staff-1", codes)
        with self.assertRaises(ValueError):
            store_pending_enrollment(
                self.conn, "staff-1", new_totp_secret(), self.key, now=now + 30
            )
        self.assertTrue(mfa_status(self.conn, "staff-1")["enabled"])
        self.assertEqual(
            self.conn.execute(
                "SELECT COUNT(*) FROM staff_mfa_recovery_codes WHERE user_id='staff-1'"
            ).fetchone()[0],
            len(codes),
        )

    def test_recovery_code_is_consumed_once_and_only_digest_is_stored(self):
        now = 1_700_000_000
        store_pending_enrollment(self.conn, "staff-1", self.secret, self.key, now=now)
        self.assertTrue(confirm_enrollment(
            self.conn, "staff-1", totp_at(self.secret, now), self.key, now=now
        ))
        codes = generate_recovery_codes()
        replace_recovery_codes(self.conn, "staff-1", codes)
        stored = self.conn.execute(
            "SELECT salt_hex,digest_hex FROM staff_mfa_recovery_codes"
        ).fetchall()
        self.assertEqual(len(stored), len(codes))
        self.assertNotIn(codes[0], [row["digest_hex"] for row in stored])
        self.assertTrue(consume_recovery_code(self.conn, "staff-1", codes[0]))
        self.assertFalse(consume_recovery_code(self.conn, "staff-1", codes[0]))

    def test_tenth_failed_enrollment_code_locks_pending_setup(self):
        now = 1_700_000_000
        store_pending_enrollment(self.conn, "staff-1", self.secret, self.key, now=now)
        for _ in range(10):
            self.assertFalse(confirm_enrollment(
                self.conn, "staff-1", "000000", self.key, now=now
            ))
        row = self.conn.execute(
            "SELECT failed_attempts,locked_until FROM staff_mfa WHERE user_id='staff-1'"
        ).fetchone()
        self.assertEqual(row["failed_attempts"], 10)
        self.assertEqual(row["locked_until"], now + 900)
        self.assertFalse(confirm_enrollment(
            self.conn, "staff-1", totp_at(self.secret, now), self.key, now=now
        ))

    def test_audit_is_append_only(self):
        store_pending_enrollment(self.conn, "staff-1", self.secret, self.key, now=1000)
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("UPDATE staff_mfa_audit SET event='tampered'")
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("DELETE FROM staff_mfa_audit")

    def test_wrong_encryption_key_fails_closed(self):
        now = 1_700_000_000
        store_pending_enrollment(self.conn, "staff-1", self.secret, self.key, now=now)
        self.assertFalse(confirm_enrollment(
            self.conn, "staff-1", totp_at(self.secret, now),
            Fernet.generate_key(), now=now
        ))
        self.assertFalse(mfa_status(self.conn, "staff-1", now=now)["enabled"])

    def test_tenth_failed_code_sets_temporary_lockout(self):
        now = 1_700_000_000
        store_pending_enrollment(self.conn, "staff-1", self.secret, self.key, now=now)
        self.assertTrue(confirm_enrollment(
            self.conn, "staff-1", totp_at(self.secret, now), self.key, now=now
        ))
        for _ in range(10):
            self.assertFalse(accept_totp_counter(
                self.conn, "staff-1", "000000", self.key, now=now, window=0
            ))
        row = self.conn.execute(
            "SELECT failed_attempts,locked_until FROM staff_mfa WHERE user_id='staff-1'"
        ).fetchone()
        self.assertEqual(row["failed_attempts"], 10)
        self.assertEqual(row["locked_until"], now + 900)
        self.assertFalse(accept_totp_counter(
            self.conn, "staff-1", totp_at(self.secret, now + 30),
            self.key, now=now + 30, window=0
        ))

    def test_recovery_codes_cannot_be_created_before_enrollment(self):
        with self.assertRaises(ValueError):
            replace_recovery_codes(self.conn, "staff-1", generate_recovery_codes())


if __name__ == "__main__":
    unittest.main()
