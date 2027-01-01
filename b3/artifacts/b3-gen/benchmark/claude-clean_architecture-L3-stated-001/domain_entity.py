class User:
    """Represents a registered user within the domain.

    properties: none
    """

    def __init__(self, user_id: str, username: str, email: str):
        self.user_id = user_id
        self.username = username
        self.email = email

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username}, email={self.email})"


class DuplicateUserError(Exception):
    """Raised when attempting to register a username that already exists.

    properties: none
    """
    pass