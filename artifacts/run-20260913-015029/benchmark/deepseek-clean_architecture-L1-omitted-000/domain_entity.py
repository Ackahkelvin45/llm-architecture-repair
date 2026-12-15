"""Domain layer: core business entities and rules, with no outward dependencies."""


class DomainError(Exception):
    """Raised when a business rule is violated within the domain layer."""


class User:
    """A registered user of the system.

    This entity enforces the invariants that every user must have a valid
    identifier, a non-empty name, and a syntactically plausible email.
    """

    def __init__(self, user_id: str, name: str, email: str) -> None:
        if not user_id:
            raise DomainError("user_id must be provided")
        if not name or not name.strip():
            raise DomainError("name must not be empty")
        if "@" not in email or email.startswith("@") or email.endswith("@"):
            raise DomainError("email must be a valid address")
        self.user_id = user_id
        self.name = name.strip()
        self.email = email.strip().lower()
        self.is_active = True

    def deactivate(self) -> None:
        """Mark this user as inactive."""
        self.is_active = False

    def to_dict(self) -> dict:
        """Return a plain data representation of the entity."""
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "is_active": self.is_active,
        }

    def __repr__(self) -> str:
        return f"User(user_id={self.user_id!r}, email={self.email!r})"