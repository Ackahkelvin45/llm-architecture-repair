"""Domain model module: defines the core User entity."""


class User:
    """Represents a registered user in the system.

    This is a plain domain entity: it only carries data and the
    invariants that make a User a User (i.e. it knows how to
    represent itself), but no persistence or orchestration logic.
    """

    def __init__(self, user_id: int, username: str, email: str, password_hash: str):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self) -> dict:
        """Return a dictionary representation safe for external use."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }

    def __repr__(self) -> str:
        return f"User(id={self.user_id}, username={self.username!r}, email={self.email!r})"