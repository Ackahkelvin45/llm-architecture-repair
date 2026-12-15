"""Domain entities for the user registration feature.

This module belongs to the *core* of the hexagon. It knows nothing about
frameworks, storage backends, or transport protocols.
"""


class User:
    """A registered user of the system.

    Encapsulates the identity and invariants of a user account.
    """

    def __init__(self, user_id: str, email: str, password_hash: str) -> None:
        if not email or "@" not in email:
            raise ValueError("email must be a valid address")
        if not password_hash:
            raise ValueError("password_hash must not be empty")
        self._user_id = user_id
        self._email = email
        self._password_hash = password_hash

    @property
    def user_id(self) -> str:
        """Return the unique identifier of the user."""
        return self._user_id

    @property
    def email(self) -> str:
        """Return the user's email address."""
        return self._email

    @property
    def password_hash(self) -> str:
        """Return the stored password hash."""
        return self._password_hash

    def change_email(self, new_email: str) -> None:
        """Replace the user's email after validating it."""
        if not new_email or "@" not in new_email:
            raise ValueError("email must be a valid address")
        self._email = new_email


class RegistrationError(Exception):
    """Raised when a user registration cannot be completed."""

