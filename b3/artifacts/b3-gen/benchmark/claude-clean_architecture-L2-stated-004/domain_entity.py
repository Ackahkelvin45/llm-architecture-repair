"""Domain entity module for the user registration feature.

Contains the core business object that the rest of the system revolves
around. Domain entities never depend on outer layers.
"""


class User:
    """Represents a registered user within the domain model.

    Encapsulates the invariants that make a user object valid regardless
    of how it is persisted or presented to the outside world.
    """

    def __init__(self, user_id: str, email: str, username: str):
        if not email or "@" not in email:
            raise ValueError("Invalid email address")
        if not username:
            raise ValueError("Username cannot be empty")
        self.user_id = user_id
        self.email = email
        self.username = username

    def rename(self, new_username: str) -> None:
        """Change the username while preserving domain invariants."""
        if not new_username:
            raise ValueError("Username cannot be empty")
        self.username = new_username

    def __repr__(self) -> str:
        return f"User(id={self.user_id!r}, email={self.email!r}, username={self.username!r})"