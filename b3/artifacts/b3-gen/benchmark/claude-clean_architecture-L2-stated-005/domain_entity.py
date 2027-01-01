"""Domain entities and exceptions for the user registration feature."""


class User:
    """
    Represents a registered user within the system.

    A User is a core domain concept identified by a unique username and
    associated with a contact email address.
    """

    def __init__(self, username, email):
        self.username = username
        self.email = email

    def __eq__(self, other):
        if not isinstance(other, User):
            return NotImplemented
        return self.username == other.username and self.email == other.email

    def __repr__(self):
        return f"User(username={self.username!r}, email={self.email!r})"


class DuplicateUserError(Exception):
    """
    Raised when an attempt is made to register a username that already
    exists in the system.
    """
    pass