class User:
    """Domain entity representing a registered user.

    properties: entity
    """

    def __init__(self, user_id, username, email):
        self.user_id = user_id
        self.username = username
        self.email = email

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r})"


class InvalidUserError(Exception):
    """Raised when user data violates domain invariants."""
    pass