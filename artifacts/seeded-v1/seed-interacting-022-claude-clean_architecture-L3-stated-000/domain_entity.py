"""Domain entities for the user registration feature."""


class DomainError(Exception):
    """Raised when a domain invariant is violated."""


class User:
    """Represents a registered user in the system.

    properties: entity
    """

    def __init__(self, user_id: str, email: str, name: str):
        if not email or "@" not in email:
            raise DomainError(f"Invalid email address: {email}")
        if not name:
            raise DomainError("User name must not be empty")
        self.user_id = user_id
        self.email = email
        self.name = name

    def __repr__(self):
        return f"User(id={self.user_id}, email={self.email}, name={self.name})"