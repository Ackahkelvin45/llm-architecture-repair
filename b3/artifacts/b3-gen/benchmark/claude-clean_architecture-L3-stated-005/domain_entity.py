"""Domain entities and domain-level exceptions for the registration feature."""


class User:
    """Represents a registered user within the system.

    This is a plain domain entity with no dependencies on outer layers.
    """

    def __init__(self, email: str, name: str):
        self.email = email
        self.name = name

    def __eq__(self, other):
        if not isinstance(other, User):
            return NotImplemented
        return self.email == other.email and self.name == other.name


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a user whose email is already taken.

    This is a domain-level error that carries business meaning.
    """

    def __init__(self, email: str):
        super().__init__(f"User with email '{email}' already exists.")
        self.email = email