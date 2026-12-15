"""Domain model for user accounts.

properties: authenticated
"""


class User:
    """Represents a registered user in the system.

    properties: authenticated
    """

    def __init__(self, username: str, password_hash: str, authenticated: bool = False):
        """Initialise the user with credentials and a session flag."""
        self.username = username
        self.password_hash = password_hash
        self._authenticated = authenticated

    def is_authenticated(self) -> bool:
        """Return whether this user currently holds an authenticated session."""
        return self._authenticated

    def mark_authenticated(self) -> None:
        """Flip the session flag to authenticated."""
        self._authenticated = True

    def mark_logged_out(self) -> None:
        """Flip the session flag back to anonymous."""
        self._authenticated = False

    def verify_password(self, password_hash: str) -> bool:
        """Compare a candidate hash against the stored credential hash."""
        return self.password_hash == password_hash

    def __repr__(self) -> str:
        """Return a debug representation of the user."""
        return f"User(username={self.username!r}, authenticated={self._authenticated})"