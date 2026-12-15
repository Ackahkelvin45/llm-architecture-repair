"""Domain entities for the user registration feature.

This module is the innermost layer of the Clean Architecture. It contains
pure business objects and rules, and it has no knowledge of databases,
frameworks, or transport mechanisms. It must not import any other layer.
"""


class User:
    """A registered user of the system.

    A user is identified by a unique id and has a unique email address.
    This is a pure domain object: it holds data and enforces invariants
    that do not depend on any external concern.
    """

    def __init__(self, user_id: int, email: str, display_name: str) -> None:
        self._user_id = user_id
        self._email = email
        self._display_name = display_name
        self._validate()

    def _validate(self) -> None:
        """Enforce core business invariants for a user."""
        if not self._email or "@" not in self._email:
            raise ValueError("A user must have a valid email address.")
        if not self._display_name or not self._display_name.strip():
            raise ValueError("A user must have a non-empty display name.")

    @property
    def user_id(self) -> int:
        """Return the unique identifier of the user."""
        return self._user_id

    @property
    def email(self) -> str:
        """Return the user's email address."""
        return self._email

    @property
    def display_name(self) -> str:
        """Return the user's display name."""
        return self._display_name

    def __repr__(self) -> str:
        return f"User(user_id={self._user_id!r}, email={self._email!r})"


class RegistrationError(Exception):
    """Raised when a registration request violates a domain rule."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)