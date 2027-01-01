"""Infrastructure layer: concrete adapters for persistence and hashing.

Implements the ports declared in application_service.py using only the
standard library (in-memory dict storage and sha256 hashing).
"""

import hashlib
from typing import Dict, Optional

from domain_entity import User, Email, Password
from application_service import UserRepository, PasswordHasher


class InMemoryUserRepository(UserRepository):
    """Adapter: stores users in a process-local dictionary keyed by email."""

    def __init__(self):
        self._by_email: Dict[str, User] = {}

    def find_by_email(self, email: Email) -> Optional[User]:
        """Look up a user by normalized email value."""
        return self._by_email.get(email.value)

    def save(self, user: User) -> None:
        """Store the user, indexed by its email value."""
        self._by_email[user.email.value] = user


class Sha256PasswordHasher(PasswordHasher):
    """Adapter: hashes passwords using SHA-256 with a static pepper.

    NOTE: This is intentionally simple (stdlib-only) for demonstration;
    a real system would use a salted, slow KDF such as bcrypt/scrypt/argon2.
    """

    _PEPPER = "clean-architecture-demo-pepper"

    def hash(self, password: Password) -> str:
        """Return the hex digest of the peppered password."""
        payload = (password.plain_text + self._PEPPER).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()