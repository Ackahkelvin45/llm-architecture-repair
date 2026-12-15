"""Core domain module.

Contains the pure business entities for the user-registration feature.
This module has NO dependencies on ports or adapters, only standard library.
"""

import hashlib
import uuid
from dataclasses import dataclass, field


@dataclass
class User:
    """Represents a registered user in the system.

    This is a pure domain entity: it knows nothing about databases,
    HTTP, or any external infrastructure.
    """

    username: str
    email: str
    password_hash: str
    user_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    @staticmethod
    def hash_password(raw_password: str) -> str:
        """Hash a raw password using SHA-256 (kept simple, no third-party libs)."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()

    def verify_password(self, raw_password: str) -> bool:
        """Check whether the provided raw password matches this user's hash."""
        return self.password_hash == self.hash_password(raw_password)


class DomainError(Exception):
    """Raised when a business rule of the domain is violated."""