"""Domain layer for user registration.

Contains pure business entities and value objects with no dependency on
frameworks, storage, or transport concerns.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Email:
    """Value object representing a validated email address."""

    value: str

    def __post_init__(self) -> None:
        if "@" not in self.value or "." not in self.value.split("@")[-1]:
            raise ValueError("invalid email address")


@dataclass
class User:
    """Domain entity representing a registered user."""

    user_id: str
    email: str
    display_name: str
    password_hash: str = field(repr=False)

    @classmethod
    def register(cls, email: str, password: str, display_name: str) -> "User":
        """Factory creating a new User with hashed credentials."""
        return cls(
            user_id=str(uuid.uuid4()),
            email=email,
            display_name=display_name.strip(),
            password_hash=cls._hash_password(password),
        )

    @staticmethod
    def _hash_password(password: str) -> str:
        # Simple deterministic stand-in for a real hash; no third-party deps.
        import hashlib
        return hashlib.sha256(password.encode("utf-8")).hexdigest()