"""Model layer: password hashing helper.

No view or controller imports are permitted in the model layer.
"""


class PasswordHasher:
    """Handles hashing and verification of raw passwords.

    properties: authenticated
    """

    def __init__(self, salt: str = "static-salt"):
        self._salt = salt

    def hash(self, raw_password: str) -> str:
        """Produce a deterministic hash for a raw password."""
        return f"{self._salt}:{raw_password[::-1]}"

    def matches(self, raw_password: str, password_hash: str) -> bool:
        """Return True when the raw password hashes to the stored value."""
        return self.hash(raw_password) == password_hash