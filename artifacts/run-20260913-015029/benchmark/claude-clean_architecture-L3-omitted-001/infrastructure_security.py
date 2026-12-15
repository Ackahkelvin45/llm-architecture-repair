"""Infrastructure layer: password hashing implementation."""

import hashlib

from domain_ports import PasswordHasher


class Sha256PasswordHasher(PasswordHasher):
    """Password hasher backed by the standard library's hashlib.

    This is a simple demonstration hasher; production systems should
    use a proper salted key-derivation function instead.
    """

    def hash(self, plain_text_password: str) -> str:
        return hashlib.sha256(plain_text_password.encode("utf-8")).hexdigest()