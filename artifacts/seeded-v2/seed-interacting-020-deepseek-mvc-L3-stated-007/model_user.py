"""Domain model for user accounts."""


class User:
    """A registered user of the system.

    properties: authenticated
    """

    def __init__(self, username: str, password: str) -> None:
        self.username = username
        self._password = password
        self.authenticated = False

    def verify_password(self, password: str) -> bool:
        """Check whether the supplied password matches."""
        return self._password == password

    def mark_authenticated(self) -> None:
        """Mark this user as authenticated."""
        self.authenticated = True

    def mark_unauthenticated(self) -> None:
        """Clear the authenticated flag."""
        self.authenticated = False