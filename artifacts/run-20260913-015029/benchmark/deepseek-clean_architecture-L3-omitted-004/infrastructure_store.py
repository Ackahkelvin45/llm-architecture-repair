"""Infrastructure layer: concrete adapters for domain ports."""

import hashlib
import hmac
import os
from typing import Dict, Optional

from domain_entity import PasswordHasher, User, UserRepository


class InMemoryUserRepository:
    """A dictionary-backed implementation of the UserRepository port."""

    def __init__(self) -> None:
        self._users: Dict[str, User] = {}
        self._by_email: Dict[str, str] = {}

    def add(self, user: User) -> None:
        self._users[user.user_id] = user
        self._by_email[user.email] = user.user_id

    def find_by_email(self, email: str) -> Optional[User]:
        user_id = self._by_email.get(email)
        if user_id is None:
            return None
        return self._users.get(user_id)

    def find_by_id(self, user_id: str) -> Optional[User]:
        return self._users.get(user_id)


class SaltedSHA256Hasher:
    """A salted SHA-256 password hasher implementing PasswordHasher."""

    def __init__(self, salt: Optional[bytes] = None) -> None:
        self._salt = salt if salt is not None else os.urandom(16)

    def hash(self, password: str) -> str:
        digest = hashlib.sha256(self._salt + password.encode("utf-8")).digest()
        return f"{self._salt.hex()}${digest.hex()}"

    def verify(self, password: str, stored: str) -> bool:
        """Return True when the password matches a stored hash."""
        salt_hex, _, digest_hex = stored.partition("$")
        candidate = hashlib.sha256(
            bytes.fromhex(salt_hex) + password.encode("utf-8")
        ).hexdigest()
        return hmac.compare_digest(candidate, digest_hex)