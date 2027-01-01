from dataclasses import dataclass


class DomainError(Exception):
    """Raised when a domain invariant is violated.

    properties: none
    """
    pass


@dataclass
class User:
    """Represents a registered user within the domain model.

    properties: none
    """
    user_id: str
    email: str
    name: str

    def validate(self) -> None:
        """Ensure the user satisfies basic domain invariants."""
        if not self.email or "@" not in self.email:
            raise DomainError(f"Invalid email address: {self.email!r}")
        if not self.name.strip():
            raise DomainError("User name must not be empty")