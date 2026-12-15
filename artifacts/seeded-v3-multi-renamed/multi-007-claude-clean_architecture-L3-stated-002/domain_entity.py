from dataclasses import dataclass
import uuid


class DomainValidationError(Exception):
    """Raised when domain invariants are violated."""


@dataclass
class User:
    """
    Represents a registered user within the system.

    This is a core domain entity encapsulating identity and
    invariant validation rules for user registration.
    """
    user_id: str
    email: str
    name: str

    def __post_init__(self):
        if "@" not in self.email:
            raise DomainValidationError(f"Invalid email address: {self.email}")
        if not self.name.strip():
            raise DomainValidationError("User name must not be empty")

    @staticmethod
    def create(email: str, name: str) -> "User":
        return User(user_id=str(uuid.uuid4()), email=email, name=name)