"""Core domain module: contains the enterprise entities and domain exceptions.

In Hexagonal Architecture, the core holds the business entities and rules
that are completely independent from any external technology (web framework,
database, messaging system, etc.).
"""

from dataclasses import dataclass
import re


class DomainError(Exception):
    """Raised when a domain invariant is violated."""


@dataclass
class User:
    """Represents a registered user of the system.

    This is a plain domain entity with no dependency on infrastructure
    concerns such as databases or web frameworks.
    """

    user_id: str
    email: str
    display_name: str

    def validate(self) -> None:
        """Validate the invariants of the User entity.

        Raises:
            DomainError: if the email format is invalid or the display
                name is empty.
        """
        if not self.display_name or not self.display_name.strip():
            raise DomainError("Display name must not be empty.")

        email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        if not re.match(email_pattern, self.email):
            raise DomainError(f"Invalid email address: {self.email}")