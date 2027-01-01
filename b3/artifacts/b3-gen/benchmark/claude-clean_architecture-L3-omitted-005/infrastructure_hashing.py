"""Infrastructure layer: password hashing adapter.

Implements the PasswordHasher port declared in the application layer,
using only the Python standard library (hashlib).
"""

import hashlib

from application_service import PasswordHasher


class Sha256PasswordHasher(PasswordHasher):
    """A PasswordHasher implementation using SHA-256 with a static salt.

    Not meant for real production security; illustrates how an
    infrastructure adapter fulfills an application-layer port.
    """

    def __init__(self, salt: str = "clean-arch-demo-salt"):
        self._salt = salt

    def hash(self, raw_password: str) -> str:
        """Return the hex digest of salted SHA-256 over raw_password."""
        payload = (self._salt + raw_password).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()