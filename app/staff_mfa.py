"""Staff MFA primitives. Not wired to login routes until the deployment key and full workflow are approved.

This module contains only cryptographic helpers; it does not create sessions, assign roles,
or enable applicant-record access.
"""
import base64
import hashlib
import hmac
import secrets
import struct
import time
from urllib.parse import quote

from cryptography.fernet import Fernet, InvalidToken


def new_totp_secret(length: int = 20) -> str:
    if length < 20 or length > 64:
        raise ValueError("TOTP secret length must be between 20 and 64 bytes.")
    return base64.b32encode(secrets.token_bytes(length)).decode("ascii").rstrip("=")


def _decode_secret(secret: str) -> bytes:
    if not isinstance(secret, str) or not secret or len(secret) > 128:
        raise ValueError("Invalid TOTP secret.")
    padded = secret.upper() + ("=" * ((8 - len(secret) % 8) % 8))
    try:
        return base64.b32decode(padded, casefold=True)
    except Exception as exc:
        raise ValueError("Invalid TOTP secret.") from exc


def totp_at(secret: str, timestamp: int, step: int = 30, digits: int = 6) -> str:
    if step < 1 or digits != 6:
        raise ValueError("Only six-digit TOTP with a positive time step is supported.")
    key = _decode_secret(secret)
    counter = int(timestamp) // step
    digest = hmac.new(key, struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    binary = struct.unpack(">I", digest[offset:offset + 4])[0] & 0x7FFFFFFF
    return str(binary % (10 ** digits)).zfill(digits)


def verify_totp(secret: str, code: str, *, now: int | None = None,
                window: int = 1, last_counter: int | None = None) -> int | None:
    """Return matched time counter, or None. Caller MUST persist last_counter atomically."""
    if not isinstance(code, str) or len(code) != 6 or not code.isdigit():
        return None
    if window < 0 or window > 2:
        raise ValueError("TOTP verification window must be between 0 and 2.")
    current = int(time.time() if now is None else now) // 30
    for counter in range(current - window, current + window + 1):
        if counter < 0 or (last_counter is not None and counter <= last_counter):
            continue
        expected = totp_at(secret, counter * 30)
        if hmac.compare_digest(expected, code):
            return counter
    return None


def encrypt_totp_secret(secret: str, fernet_key: str | bytes) -> bytes:
    """Encrypt a TOTP secret using a dedicated Fernet key from the hosting secret store."""
    _decode_secret(secret)
    key = fernet_key.encode("ascii") if isinstance(fernet_key, str) else fernet_key
    return Fernet(key).encrypt(secret.encode("ascii"))


def decrypt_totp_secret(ciphertext: bytes, fernet_key: str | bytes) -> str:
    key = fernet_key.encode("ascii") if isinstance(fernet_key, str) else fernet_key
    try:
        secret = Fernet(key).decrypt(ciphertext).decode("ascii")
        _decode_secret(secret)
        return secret
    except (InvalidToken, UnicodeDecodeError, ValueError) as exc:
        raise ValueError("MFA secret cannot be decrypted with the configured key.") from exc


def generate_recovery_codes(count: int = 10) -> list[str]:
    if count < 5 or count > 20:
        raise ValueError("Recovery-code count must be between 5 and 20.")
    return [secrets.token_hex(10).upper() for _ in range(count)]


def hash_recovery_code(code: str, *, salt: bytes | None = None) -> tuple[str, str]:
    normalized = "".join(ch for ch in str(code).upper() if ch.isalnum())
    if len(normalized) != 20:
        raise ValueError("Invalid recovery code.")
    actual_salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", normalized.encode("ascii"), actual_salt, 200_000)
    return actual_salt.hex(), digest.hex()


def verify_recovery_code(code: str, salt_hex: str, digest_hex: str) -> bool:
    try:
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
        normalized = "".join(ch for ch in str(code).upper() if ch.isalnum())
        if len(normalized) != 20 or len(salt) != 16 or len(expected) != 32:
            return False
        actual = hashlib.pbkdf2_hmac("sha256", normalized.encode("ascii"), salt, 200_000)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def provisioning_uri(secret: str, account_name: str, issuer: str = "BharatLegal AI") -> str:
    _decode_secret(secret)
    if not account_name or len(account_name) > 254 or not issuer or len(issuer) > 64:
        raise ValueError("Invalid authenticator account details.")
    label = quote(f"{issuer}:{account_name}", safe="")
    return (f"otpauth://totp/{label}?secret={quote(secret)}&issuer={quote(issuer)}"
            "&algorithm=SHA1&digits=6&period=30")
