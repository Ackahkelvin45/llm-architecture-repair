"""Password hashing utility used by the service layer."""

import hashlib
import os


class PasswordHasher:
    """Hashes and verifies passwords using salted SHA-256."""

    def __init__(self, salt: bytes = None) -> None:
        self._salt = salt or os.urandom(16)

    def hash(self, password: str) -> str:
        """Return a hex digest for the given plaintext password."""
        digest = hashlib.sha256(self._salt + password.encode("utf-8")).hexdigest()
        return f"{self._salt.hex()}${digest}"

    def verify(self, password: str, stored: str) -> bool:
        """Check a plaintext password against a stored hash."""
        try:
            salt_hex, digest = stored.split("$", 1)
        except ValueError:
            return False
        candidate = hashlib.sha256(
            bytes.fromhex(salt_hex) + password.encode("utf-8")
        ).hexdigest()
        return candidate == digest