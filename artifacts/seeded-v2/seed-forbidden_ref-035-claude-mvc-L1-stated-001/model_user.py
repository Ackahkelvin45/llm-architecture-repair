"""Domain model module defining the User entity."""


class User:
    """Represents a registered user in the system.

    This is a plain domain entity with no dependencies on
    controller or view layers, in line with MVC constraints.
    """

    def __init__(self, user_id: int, username: str, password_hash: str, email: str):
        self.user_id = user_id
        self.username = username
        self.password_hash = password_hash
        self.email = email

    def to_dict(self) -> dict:
        """Return a serializable representation of the user (without secrets)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r}, email={self.email!r})"