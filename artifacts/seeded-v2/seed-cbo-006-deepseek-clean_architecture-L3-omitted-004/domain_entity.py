"""Domain layer: entities, value rules, and boundary contracts.

This module has no dependencies on other layers; it defines the
interfaces (ports) that infrastructure must satisfy.
"""

import hashlib
import re
import uuid
from dataclasses import dataclass, field
from typing import Optional, Protocol
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1, SeedPeerDomain2, SeedPeerDomain3, SeedPeerDomain4
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1, SeedPeerInfrastructure2

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class RegistrationError(Exception):
    """Raised when a registration request violates a domain rule."""


def validate_email(email: str) -> bool:
    """Return True when the email looks structurally valid."""
    return bool(_EMAIL_RE.match(email))


def validate_password(password: str) -> bool:
    """Return True when the password meets minimum complexity."""
    return len(password) >= 8


@dataclass
class User:
    """A registered user aggregate root."""

    user_id: str
    email: str
    display_name: str
    password_hash: str
    active: bool = field(default=True)

    @classmethod
    def create(
        cls,
        email: str,
        display_name: str,
        password_hash: str,
    ) -> "User":
        """Build a fresh, active user with a generated identifier."""
        return cls(
            user_id=str(uuid.uuid4()),
            email=email,
            display_name=display_name,
            password_hash=password_hash,
        )

    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerDomain0, p3: SeedPeerDomain1, p4: SeedPeerDomain2, p5: SeedPeerDomain3, p6: SeedPeerDomain4, p7: SeedPeerInfrastructure0, p8: SeedPeerInfrastructure1, p9: SeedPeerInfrastructure2):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)


class UserRepository(Protocol):
    """Port describing persistence operations for users."""

    def add(self, user: User) -> None:
        """Persist a newly created user."""
        ...

    def find_by_email(self, email: str) -> Optional[User]:
        """Return the user with the given email, if any."""
        ...

    def find_by_id(self, user_id: str) -> Optional[User]:
        """Return the user with the given identifier, if any."""
        ...


class PasswordHasher(Protocol):
    """Port describing password hashing behaviour."""

    def hash(self, password: str) -> str:
        """Return a stable, non-reversible representation of the password."""
        ...