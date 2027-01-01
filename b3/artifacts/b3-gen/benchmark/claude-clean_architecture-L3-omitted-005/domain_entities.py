"""Domain layer: core business entities, value objects and domain errors.

This module has no dependencies on any other layer. It defines the
ubiquitous language of the user-registration feature.
"""


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidEmailError(DomainError):
    """Raised when an email value does not satisfy domain invariants."""


class DuplicateUserError(DomainError):
    """Raised when attempting to register a user that already exists."""


class Email:
    """Value object representing a validated email address.

    Encapsulates the validation rule so that an invalid email can never
    exist inside the domain once constructed.
    """

    def __init__(self, address: str):
        if not address or "@" not in address or "." not in address.split("@")[-1]:
            raise InvalidEmailError(f"'{address}' is not a valid email address")
        self._address = address.strip().lower()

    @property
    def address(self) -> str:
        """Return the normalized email string."""
        return self._address

    def __eq__(self, other):
        return isinstance(other, Email) and self._address == other._address

    def __hash__(self):
        return hash(self._address)

    def __repr__(self):
        return f"Email({self._address!r})"


class User:
    """Domain entity representing a registered user.

    Carries identity (user_id) and the invariants that must always hold
    for a user object (non-empty username, valid email, hashed password).
    """

    def __init__(self, user_id: int, username: str, email: Email, password_hash: str):
        if not username or not username.strip():
            raise DomainError("username must not be empty")
        if not password_hash:
            raise DomainError("password_hash must not be empty")
        self.user_id = user_id
        self.username = username.strip()
        self.email = email
        self.password_hash = password_hash

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r}, email={self.email.address!r})"