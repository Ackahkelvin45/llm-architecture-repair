"""Infrastructure layer: password hashing implementations."""

import hashlib


class PasswordHasher:
    """Hashes and verifies passwords."""

    def hash(self, password: str) -> str:
        """Return a deterministic hash of the password."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def verify(self, password: str, password_hash: str) -> bool:
        """Return True when the password matches the hash."""
        return self.hash(password) == password_hash