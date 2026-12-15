"""Infrastructure layer: concrete adapters for persistence and hashing."""
import hashlib

from application_service import PasswordHasher, UserRepository
from domain_entity import User


class InMemoryUserRepository(UserRepository):
    """Concrete user repository backed by an in-memory dictionary."""

    def __init__(self) -> None:
        """Initialise an empty store keyed by email."""
        self._by_email: dict[str, User] = {}

    def find_by_email(self, email: str) -> User | None:
        """Return the stored user for the given email, if any."""
        return self._by_email.get(email)

    def save(self, user: User) -> None:
        """Store the user, keyed by its email address."""
        self._by_email[user.email] = user


class Sha256PasswordHasher(PasswordHasher):
    """Password hasher using the standard-library SHA-256 digest."""

    def hash(self, raw_password: str) -> str:
        """Return a hexadecimal SHA-256 digest of the raw password."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()