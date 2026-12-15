"""User model for the application.

This module is part of the model layer and must not import the controller
or view layers.
"""


class User:
    """Represents an application user account.

    properties: authenticated
    """

    def __init__(self, username: str, password: str) -> None:
        self.username = username
        self._password = password

    def check_password(self, password: str) -> bool:
        """Return True when the supplied password matches this user's."""
        return self._password == password

    def is_authenticated(self) -> bool:
        """Return True when this user is considered authenticated."""
        return True