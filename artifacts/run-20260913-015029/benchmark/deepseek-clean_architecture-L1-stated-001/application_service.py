"""Application layer holding the registration orchestration logic."""

from domain_entity import User
from application_port import UserRepository, PasswordHasher
from domain_error import RegistrationError


class RegistrationService:
    """Orchestrates user registration across domain rules and ports."""

    def __init__(self, repository: UserRepository, hasher: PasswordHasher) -> None:
        self._repository = repository
        self._hasher = hasher

    def register(self, username: str, email: str, password: str) -> User:
        """Validate input, enforce uniqueness, hashing, and persist the user."""
        if not username or len(username) < 3:
            raise RegistrationError("Username must be at least 3 characters.")
        if "@" not in email:
            raise RegistrationError("Email address is not valid.")
        if len(password) < 8:
            raise RegistrationError("Password must be at least 8 characters.")
        if self._repository.find_by_username(username) is not None:
            raise RegistrationError("Username is already taken.")
        if self._repository.find_by_email(email) is not None:
            raise RegistrationError("Email is already registered.")

        password_hash = self._hasher.hash(password)
        user = User.create(username=username, email=email, password_hash=password_hash)
        self._repository.save(user)
        return user