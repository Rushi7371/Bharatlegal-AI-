import unittest

from cryptography.fernet import Fernet

from app.staff_mfa import (
    decrypt_totp_secret,
    encrypt_totp_secret,
    generate_recovery_codes,
    hash_recovery_code,
    new_totp_secret,
    provisioning_uri,
    totp_at,
    verify_recovery_code,
    verify_totp,
)


class StaffMFAPrimitiveTests(unittest.TestCase):
    def test_totp_matches_rfc_6238_sha1_six_digit_vector(self):
        secret = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"
        self.assertEqual(totp_at(secret, 59), "287082")

    def test_totp_verification_returns_counter_and_rejects_replay(self):
        secret = new_totp_secret()
        code = totp_at(secret, 1_700_000_000)
        matched = verify_totp(secret, code, now=1_700_000_000, window=0)
        self.assertEqual(matched, 1_700_000_000 // 30)
        self.assertIsNone(verify_totp(secret, code, now=1_700_000_000,
                                      window=0, last_counter=matched))

    def test_totp_rejects_malformed_codes_and_invalid_windows(self):
        secret = new_totp_secret()
        self.assertIsNone(verify_totp(secret, "12345", now=1_700_000_000))
        self.assertIsNone(verify_totp(secret, "12a456", now=1_700_000_000))
        with self.assertRaises(ValueError):
            verify_totp(secret, "123456", now=1_700_000_000, window=3)

    def test_secret_encryption_round_trip_and_wrong_key_failure(self):
        secret = new_totp_secret()
        key = Fernet.generate_key()
        ciphertext = encrypt_totp_secret(secret, key)
        self.assertNotIn(secret.encode(), ciphertext)
        self.assertEqual(decrypt_totp_secret(ciphertext, key), secret)
        with self.assertRaises(ValueError):
            decrypt_totp_secret(ciphertext, Fernet.generate_key())

    def test_recovery_codes_are_salted_and_verified(self):
        codes = generate_recovery_codes()
        self.assertEqual(len(codes), 10)
        self.assertEqual(len(set(codes)), 10)
        salt, digest = hash_recovery_code(codes[0])
        self.assertTrue(verify_recovery_code(codes[0], salt, digest))
        self.assertFalse(verify_recovery_code(codes[1], salt, digest))
        self.assertFalse(verify_recovery_code("bad", salt, digest))

    def test_provisioning_uri_is_otpauth_and_contains_no_password(self):
        secret = new_totp_secret()
        uri = provisioning_uri(secret, "reviewer@example.com")
        self.assertTrue(uri.startswith("otpauth://totp/"))
        self.assertIn("secret=" + secret, uri)
        self.assertIn("issuer=BharatLegal%20AI", uri)
        self.assertNotIn("password", uri.lower())

    def test_secret_generation_has_sufficient_entropy(self):
        first = new_totp_secret()
        second = new_totp_secret()
        self.assertNotEqual(first, second)
        self.assertGreaterEqual(len(first), 32)


if __name__ == "__main__":
    unittest.main()
