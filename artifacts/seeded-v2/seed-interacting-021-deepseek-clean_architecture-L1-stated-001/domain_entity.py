"""Domain entities with no outward dependencies."""

import uuid
from dataclasses import dataclass, field


@dataclass
class User:
    """A registered user with a hashed password."""

    id: str
    username: str
    email: str
    password_hash: str

    @classmethod
    def create(cls, username: str, email: str, password_hash: str) -> "User":
        """Factory that assigns a new identity and normalises fields."""
        return cls(
            id=str(uuid.uuid4()),
            username=username.strip().lower(),
            email=email.strip().lower(),
            password_hash=password_hash,
        )

    def describe(self) -> str:
        """Return a human-readable summary of the user."""
        return f"{self.username} <{self.email}>"