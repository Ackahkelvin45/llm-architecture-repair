"""Domain layer: core business entities, value objects and domain errors.

This module has zero dependencies on any other layer. It expresses the
fundamental business rules of the "user registration" feature.
"""


class DomainError(Exception):
    """Base class for all errors raised by the domain layer."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain rules."""


class UserAlreadyExistsError(DomainError):
    """Raised when attempting to register a user that already exists."""


class EmailAddress:
    """Value object representing a validated, normalized email address.

    Equality and hashing are based on the normalized (lower-cased) value,
    so two EmailAddress instances with different casing are considered
    equal -- enforcing a core business rule of the registration feature.
    """

    def __init__(self, raw_value: str):
        if not raw_value or "@" not in raw_value:
            raise InvalidEmailError(f"'{raw_value}' is not a valid email address")
        local, _, domain = raw_value.partition("@")
        if not local or not domain or "." not in domain:
            raise InvalidEmailError(f"'{raw_value}' is not a valid email address")
        self._value = raw_value.strip().lower()

    @property
    def value(self) -> str:
        """Return the normalized string form of the email address."""
        return self._value

    def __eq__(self, other):
        return isinstance(other, EmailAddress) and self._value == other._value

    def __hash__(self):
        return hash(self._value)

    def __repr__(self):
        return f"EmailAddress({self._value!r})"


class User:
    """Entity representing a registered user of the system.

    Identity is defined by `user_id`; two users with the same id are the
    same entity even if other attributes differ.
    """

    def __init__(self, user_id: int, username: str, email: EmailAddress,
                 password_hash: str):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def __eq__(self, other):
        return isinstance(other, User) and self.user_id == other.user_id

    def __repr__(self):
        return (f"User(id={self.user_id}, username={self.username!r}, "
                f"email={self.email.value!r})")