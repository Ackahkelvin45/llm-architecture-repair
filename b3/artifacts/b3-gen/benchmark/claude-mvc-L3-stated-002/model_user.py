"""Domain entity module for the user registration/login feature."""


class User:
    """Represents a registered user within the system.

    properties: username
    """

    def __init__(self, username, password_hash):
        self.username = username
        self.password_hash = password_hash

    def __repr__(self):
        return f"User(username={self.username!r})"