class User:
    """Domain entity representing a registered user.

    Holds the essential identity and contact information for a user
    that has successfully completed registration.
    """

    def __init__(self, user_id, username, email):
        self.user_id = user_id
        self.username = username
        self.email = email

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username}, email={self.email})"


class DuplicateUserError(Exception):
    """Domain error raised when attempting to register an already existing user."""
    pass