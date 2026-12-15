"""Model layer: domain entity representing an application user."""


class User:
    """Represents a registered user of the system."""

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self):
        """Return a plain-dict representation safe for external exposure."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r})"