"""Domain models for user registration.

These are pure domain objects with no knowledge of persistence or transport.
"""


class User:
    """A registered user with a unique identifier, email and name."""

    def __init__(self, user_id: int, email: str, name: str) -> None:
        self.user_id = user_id
        self.email = email
        self.name = name

    def to_dict(self) -> dict:
        """Return a plain dictionary representation of the user."""
        return {"user_id": self.user_id, "email": self.email, "name": self.name}

    def __repr__(self) -> str:
        return f"User(user_id={self.user_id!r}, email={self.email!r}, name={self.name!r})"


class RegistrationError(Exception):
    """Raised when a user registration request is invalid or fails."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message