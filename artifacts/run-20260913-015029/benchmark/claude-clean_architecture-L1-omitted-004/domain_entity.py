import re
import uuid


class DomainValidationError(Exception):
    """Raised when a domain invariant is violated (e.g. malformed email)."""


class Email:
    """Value object representing a validated e-mail address.

    Encapsulates the invariant that an e-mail must match a basic pattern.
    Being immutable, two Email instances with the same address are equal.
    """

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, address: str):
        if not address or not self._PATTERN.match(address):
            raise DomainValidationError(f"Invalid email address: {address!r}")
        self._address = address.lower()

    @property
    def address(self) -> str:
        return self._address

    def __eq__(self, other):
        return isinstance(other, Email) and self._address == other._address

    def __hash__(self):
        return hash(self._address)

    def __repr__(self):
        return f"Email({self._address!r})"


class User:
    """Domain entity representing a registered user of the system.

    Holds only business-relevant state and does not know anything about
    persistence or transport mechanisms.
    """

    def __init__(self, user_id: str, username: str, email: Email, password_hash: str):
        if not username or len(username) < 3:
            raise DomainValidationError("Username must be at least 3 characters long")
        if not password_hash:
            raise DomainValidationError("Password hash cannot be empty")

        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    @staticmethod
    def new(username: str, email: Email, password_hash: str) -> "User":
        """Factory that creates a brand new User with a generated identifier."""
        return User(user_id=str(uuid.uuid4()), username=username,
                    email=email, password_hash=password_hash)

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username}, email={self.email})"